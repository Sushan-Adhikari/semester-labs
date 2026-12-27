import threading  # Import threading to handle concurrent processing using threads
import queue  # Import queue to handle the customer queue
import random  # Import random to generate random numbers for service and arrival times
import time  # Import time to simulate delays and service times

class Customer:
    """
    This class represents a customer with an ID and random service time.
    """
    def __init__(self, customer_id):
        self.customer_id = customer_id  # Unique identifier for each customer
        self.service_time = random.randint(1, 5)  # Random service time between 1 to 5 seconds
        self.arrival_time = time.time()  # Record the arrival time of the customer
        self.start_time = None  # When the customer starts being served
        self.end_time = None  # When the customer finishes being served

class Teller(threading.Thread):
    """
    This class represents a teller thread that serves customers from the queue.
    """
    def __init__(self, teller_id, customer_queue, customers_served):
        super().__init__()  # Initialize the Thread superclass
        '''In Python, the super().__init__() call is used to initialize the superclass when subclassing. 
        In this case, Teller is a subclass of threading.Thread. By calling super().__init__(),
        you ensure that the Thread class is properly initialized, allowing the Teller class to 
        inherit and utilize all the necessary thread functionality.'''
        self.teller_id = teller_id  # Unique identifier for each teller
        self.customer_queue = customer_queue  # Shared queue from which tellers get customers
        self.customers_served = customers_served  # Shared list to keep track of served customers
        self.running = True  # Flag to control the teller's running state

    def run(self):
        while self.running:  # Keep running while the teller is active
            try:
                # Get the next customer from the queue (FCFS order)
                customer = self.customer_queue.get(timeout=1)  # Try to get a customer from the queue with a timeout
                customer.start_time = time.time()  # Record the start time of service
                print(f"Customer {customer.customer_id} is in Teller {self.teller_id}")
                time.sleep(customer.service_time)  # Simulate service time
                customer.end_time = time.time()  # Record the end time of service
                self.customers_served.append(customer)  # Add the customer to the served list
                print(f"Customer {customer.customer_id} leaves the Teller {self.teller_id}")
                self.customer_queue.task_done()  # Mark the task as done
            except queue.Empty:  # If the queue is empty, handle the exception
                continue  # Continue to the next iteration of the loop

    def stop(self):
        self.running = False  # Stop the teller thread by setting running to False

class BankSimulation:
    """
    This class simulates a bank with tellers and a customer queue using FCFS scheduling.
    """
    def __init__(self, num_tellers):
        self.customer_queue = queue.Queue(maxsize=10)  # Create a queue with a maximum size of 10 customers
        self.customers_served = []  # List to keep track of served customers
        self.tellers = [Teller(i+1, self.customer_queue, self.customers_served) for i in range(num_tellers)]  # Create a list of tellers

    def start_simulation(self):
        for teller in self.tellers:
            teller.start()  # Start each teller thread

        customer_id = 1  # Initialize the customer ID counter
        try:
            while True:  # Run the simulation indefinitely
                if not self.customer_queue.full():  # Check if the queue is not full
                    customer = Customer(customer_id)  # Create a new customer
                    self.customer_queue.put(customer)  # Add customer to the end of the queue (FCFS)
                    print(f"Customer {customer_id} enters the Queue")
                    customer_id += 1  # Increment the customer ID counter
                    time.sleep(random.uniform(2, 5))  # Random arrival time between 2 to 5 seconds
                else:
                    print("Queue is FULL.")  # Print a message if the queue is full
                    time.sleep(1)  # Wait for a while before checking the queue again
        except KeyboardInterrupt:  # Handle keyboard interrupt to stop the simulation
            print("Stopping simulation...")

        for teller in self.tellers:
            teller.stop()  # Stop each teller thread
        for teller in self.tellers:
            teller.join()  # Wait for each teller thread to finish

        self.calculate_metrics()  # Calculate and print the metrics

    def calculate_metrics(self):
        """
        Calculate and print average turnaround time, waiting time, and service time.
        """
        total_turnaround_time = 0
        total_waiting_time = 0
        total_service_time = 0
        num_customers = len(self.customers_served)

        for customer in self.customers_served:
            turnaround_time = customer.end_time - customer.arrival_time
            waiting_time = customer.start_time - customer.arrival_time  # Calculate waiting time
            service_time = customer.service_time

            total_turnaround_time += turnaround_time
            total_waiting_time += waiting_time
            total_service_time += service_time

        if num_customers > 0:
            average_turnaround_time = total_turnaround_time / num_customers
            average_waiting_time = total_waiting_time / num_customers
            average_service_time = total_service_time / num_customers

            print(f"Average Turnaround Time: {average_turnaround_time:.2f} seconds")
            print(f"Average Waiting Time: {average_waiting_time:.2f} seconds")
            print(f"Average Service Time: {average_service_time:.2f} seconds")
        else:
            print("No customers were served.")

# Main block to start the simulation
if __name__ == "__main__":
    bank_simulation = BankSimulation(num_tellers=3)  # Initialize the simulation with 3 tellers
    bank_simulation.start_simulation()  # Start the simulation
