import threading
import random
import time
from queue import Queue, PriorityQueue
import numpy as np
import matplotlib.pyplot as plt

# Constants
NUM_TELLERS = 3
NUM_CUSTOMERS = 5
QUANTUM = 2  # Time quantum for Round Robin

# Data structures to store results
results = {
    "FCFS": {"turnaround_times": [], "waiting_times": [], "response_times": [], "throughput": [0] * NUM_TELLERS},
    "SJF": {"turnaround_times": [], "waiting_times": [], "response_times": [], "throughput": [0] * NUM_TELLERS},
    "RR": {"turnaround_times": [], "waiting_times": [], "response_times": [], "throughput": [0] * NUM_TELLERS},
}

# Lock for synchronizing print statements
print_lock = threading.Lock()

class Customer:
    def __init__(self, id, arrival_time, service_time, task_type):
        self.id = id
        self.arrival_time = arrival_time
        self.service_time = service_time
        self.remaining_time = service_time
        self.task_type = task_type

    def __lt__(self, other):
        return self.service_time < other.service_time

def generate_customers():
    customers = []
    current_time = time.time()
    for i in range(NUM_CUSTOMERS):
        arrival_time = current_time + random.expovariate(1 / 2.0)
        service_time = random.expovariate(1 / 3.0)
        task_type = random.choice(["remittance", "cash", "loan"])
        customers.append(Customer(i + 1, arrival_time, service_time, task_type))
        current_time = arrival_time
    return customers

def print_status(message):
    with print_lock:
        print(message)

def teller_function(customers_queue, scheduling, results, teller_id, free_tellers):
    while True:
        if not customers_queue.empty():
            with free_tellers[teller_id]:
                if scheduling == "RR":
                    customer = customers_queue.get()
                elif scheduling == "SJF":
                    customer = customers_queue.get()[1]
                else:
                    customer = customers_queue.get()

                current_time = time.time()
                wait_time = current_time - customer.arrival_time
                start_time = current_time

                if scheduling == "RR" and customer.remaining_time > QUANTUM:
                    service_time = QUANTUM
                    customer.remaining_time -= QUANTUM
                    customers_queue.put(customer)
                else:
                    service_time = customer.remaining_time

                print_status(f"{time.strftime('%H:%M:%S', time.localtime())} - Customer {customer.id} enters Teller {teller_id + 1} for {customer.task_type}")
                time.sleep(service_time)

                if scheduling != "RR" or customer.remaining_time <= 0:
                    end_time = time.time()
                    turnaround_time = end_time - customer.arrival_time
                    response_time = start_time - customer.arrival_time
                    results["turnaround_times"].append(turnaround_time)
                    results["waiting_times"].append(wait_time)
                    results["response_times"].append(response_time)
                    results["throughput"][teller_id] += 1
                    print_status(f"{time.strftime('%H:%M:%S', time.localtime())} - Customer {customer.id} leaves Teller {teller_id + 1}")

        else:
            break

def simulate(customers, scheduling):
    queues = {task: Queue() for task in ["remittance", "cash", "loan"]}
    for customer in customers:
        if scheduling == "SJF":
            queues[customer.task_type].put((customer.service_time, customer))
        else:
            queues[customer.task_type].put(customer)

    free_tellers = [threading.Semaphore(1) for _ in range(NUM_TELLERS)]
    threads = []
    for i in range(NUM_TELLERS):
        t = threading.Thread(target=teller_function, args=(queues[["remittance", "cash", "loan"][i % 3]], scheduling, results[scheduling], i, free_tellers))
        t.start()
        threads.append(t)

    for t in threads:
        t.join()

def calculate_metrics(times):
    if len(times) == 0:
        return 0, 0
    return np.mean(times), np.std(times)

def plot_results():
    algorithms = ["FCFS", "SJF", "RR"]
    metrics = ["turnaround_times", "waiting_times", "response_times"]
    fig, axs = plt.subplots(5, 1, figsize=(10, 25))

    for i, metric in enumerate(metrics):
        for algo in algorithms:
            mean, std = calculate_metrics(results[algo][metric])
            axs[i].bar(algo, mean, yerr=std, capsize=5)
        axs[i].set_title(f'Average {metric.replace("_", " ").title()}')
        axs[i].set_ylabel('Time (s)')
        axs[i].set_xlabel('Algorithm')

    # Throughput
    for algo in algorithms:
        for i in range(NUM_TELLERS):
            axs[3].bar(f"Teller {i+1} - {algo}", results[algo]["throughput"][i])

    axs[3].set_title('Throughput per Teller')
    axs[3].set_ylabel('Number of Customers')
    axs[3].set_xlabel('Teller and Algorithm')

    # Histogram for waiting times
    for algo in algorithms:
        axs[4].hist(results[algo]["waiting_times"], alpha=0.5, label=algo)
    axs[4].set_title('Distribution of Waiting Times')
    axs[4].set_ylabel('Frequency')
    axs[4].set_xlabel('Time (s)')
    axs[4].legend()

    plt.tight_layout()
    plt.show()

# Generate customers
customers = generate_customers()

# Simulate each algorithm
simulate(customers, "FCFS")
simulate(customers, "SJF")
simulate(customers, "RR")

# Plot results
plot_results()
