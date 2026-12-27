import threading  # Import threading to handle concurrent processing using threads
import queue  # Import queue to handle the customer queue
import random  # Import random to generate random numbers for service and arrival times
import time  # Import time to simulate delays and service times
import heapq  # Import heapq to use a priority queue for the SJF scheduling

# Define a Customer class to represent each customer in the simulation
class Customer:
    def __init__(self, customer_id):
        self.customer_id = customer_id  # Unique identifier for each customer
        self.service_time = random.randint(1, 5)  # Random service time between 1 to 5 seconds
        self.start_time = None  # Initialize start time
        self.end_time = None    # Initialize end time
        self.response_time = None  # Initialize response time
        self.turnaround_time = None  # Initialize turnaround time
    '''The __lt__ method in Python is a special method used to define
    the behavior of the less-than operator (<) for instances of a class.'''
    def __lt__(self, other):
        return self.service_time < other.service_time  # Compare customers by their service time for the priority queue

# Define a Teller class, inheriting from threading.Thread to handle customers in separate threads
class Teller(threading.Thread):
    def __init__(self, teller_id, customer_queue):
        '''In Python, the super().__init__() call is used to initialize the superclass when subclassing. 
        In this case, Teller is a subclass of threading.Thread. By calling super().__init__(),
        you ensure that the Thread class is properly initialized, allowing the Teller class to 
        inherit and utilize all the necessary thread functionality.'''
        super().__init__()  # Initialize the Thread superclass
        self.teller_id = teller_id  # Unique identifier for each teller
        self.customer_queue = customer_queue  # Shared priority queue from which tellers get customers
        self.running = True  # Flag to control the teller's running state

    # Define the run method, which will be executed when the thread starts
    def run(self):
        while self.running:  # Keep running while the teller is active
            try:
                # Try to pop the customer with the shortest service time from the priority queue
                '''The use of _ in _, customer = heapq.heappop(self.customer_queue) is to ignore 
                the service_time part of the tuple retrieved from the priority queue, as only the 
                customer object is needed for further processing.'''
                _, customer = heapq.heappop(self.customer_queue)
                customer.response_time = time.time() - customer.start_time  # Calculate response time
                print(f"Customer {customer.customer_id} is in Teller {self.teller_id}")
                time.sleep(customer.service_time)  # Simulate the time taken to serve the customer
                customer.end_time = time.time()    # Record end time
                print(f"Customer {customer.customer_id} leaves the Teller {self.teller_id}")
            except IndexError:  # If the queue is empty, handle the exception
                time.sleep(1)  # Wait for a while before checking the queue again

    def stop(self):
        self.running = False  # Stop the teller thread by setting running to False

# Define a BankSimulation class to manage the entire simulation
class BankSimulation:
    def __init__(self, num_tellers):
        self.customer_queue = []  # Create an empty list to be used as a priority queue
        self.queue_lock = threading.Lock()  # Create a lock to synchronize access to the priority queue
        self.tellers = [Teller(i+1, self.customer_queue) for i in range(num_tellers)]  # Create a list of tellers

    def start_simulation(self):
        for teller in self.tellers:
            teller.start()  # Start each teller thread

        customer_id = 1  # Initialize the customer ID counter
        total_turnaround_time = 0  # Initialize total turnaround time
        total_waiting_time = 0  # Initialize total waiting time
        total_response_time = 0  # Initialize total response time
        num_customers = 0  # Initialize the number of customers

        try:
            while True:  # Run the simulation indefinitely
                if len(self.customer_queue) < 10:  # Check if the queue has less than 10 customers
                    customer = Customer(customer_id)  # Create a new customer
                    customer.start_time = time.time()  # Record start time
                    with self.queue_lock:  # Acquire the lock to ensure thread-safe access to the priority queue
                        heapq.heappush(self.customer_queue, (customer.service_time, customer))  # Add the customer to the priority queue
                    print(f"Customer {customer_id} enters the Queue at {time.strftime('%H:%M:%S', time.localtime())}")  # Record arrival time
                    customer_id += 1  # Increment the customer ID counter
                    time.sleep(random.uniform(3, 5))  # Random arrival time between 3 to 5 seconds
                else:
                    print("Queue is FULL.")  # Print a message if the queue is full
                    time.sleep(1)  # Wait for a while before checking the queue again
                
                # Calculate metrics for each served customer
                for customer in self.customer_queue:
                    if customer.end_time:
                        customer.turnaround_time = customer.end_time - customer.start_time
                        total_turnaround_time += customer.turnaround_time
                        total_response_time += customer.response_time
                        num_customers += 1
                
        except KeyboardInterrupt:  # Handle keyboard interrupt to stop the simulation
            print("Stopping simulation...")

        for teller in self.tellers:
            teller.stop()  # Stop each teller thread
        for teller in self.tellers:
            teller.join()  # Wait for each teller thread to finish

        # Calculate and print the metrics
        if num_customers > 0:
            average_turnaround_time = total_turnaround_time / num_customers
            average_waiting_time = average_turnaround_time - total_response_time / num_customers
            average_response_time = total_response_time / num_customers
            print(f"Average Turnaround Time: {average_turnaround_time:.2f} seconds")
            print(f"Average Waiting Time: {average_waiting_time:.2f} seconds")
            print(f"Average Response Time: {average_response_time:.2f} seconds")
        else:
            print("No customers were served.")

# Main block to start the simulation
if __name__ == "__main__":
    bank_simulation = BankSimulation(num_tellers=3)  # Initialize the simulation with 3 tellers
    bank_simulation.start_simulation()  # Start the simulation

