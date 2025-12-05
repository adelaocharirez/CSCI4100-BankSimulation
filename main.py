import heapq
import random
import numpy as np

ARRIVAL = 0
SERVICE_START = 1
SERVICE_END = 2
ABANDON = 3
QUEUE_CHECK = 4

PRIORITY = {'VIP': 0, 'Elderly': 1, 'Regular': 2}


class Teller(object):
    """
    Represents a Bank Teller

    Attributes:
        service_rate: float
            Long it takes service a customer
        working: bool
            Indicates if the Teller is working (True)/able to service a customer (False)
        customers_helped: int
            How many customers this Teller has helped
        time_helping: float
            The total time the Teller has been working/helping a customer

    """

    def __init__(self, name, service_rate):
        """
        Constructs a Teller object

        :param service_rate:
            Sets the rate at which the Teller is working/helping a single customer
        """
        self.name = name
        self.service_rate = service_rate
        self.working = False

        self.customers_helped = 0
        self.time_helping = 0


class Customer(object):
    """
    Represents a bank Customer

    Attributes:
        id: int
            Unique identifier of the customer
        type: str
            Indicates the which of the 3 different types of customers this customer is
        patience: float
            How long this customer is going to wait before leaving
        walk_in: bool
            If this customer is a walk in (True) or appointment (False)
    """
    def __init__(self, customer_id, customer_type, patience, walk_in):
        """
        Constructs a Customer object
        :param customer_id: Unique identifier of the customer
        :param customer_type: Type of customer
        :param patience: How long this customer is going to wait before leaving
        :param walk_in: If walking (True) or appointment (False)
        """
        self.id = customer_id
        self.type = customer_type
        self.patience = patience
        self.walk_in = walk_in  #true if walkin otherwise false


class Bank(object):
    """
    Represents a Bank,  with tellers and 3 different queues for the 3 different customers

    Attributes:
        sim_time: float
            How long the simulation will last
        current_time: float
            The time the simulation is at
        event_queue: list
            A heap of events stored as (time, event_type, customer, teller)
        vip_queue: list
            A queue of customer that are VIP (0)
        elder_queue: list
            A queue of customer that are Elderly (1)
        regular_queue: list
            A queue of customer that are Regular (2)

        wait_times: list
            A list of wait times for each customer
        abandon_count: int
            How many customers have left before being helped
        teller: list
            Contains 3 Teller objects to help customers
        customer_id: int
            The preceding ID of next customer

        vip_queue_lengths: list
        elder_queue_lengths: list
        regular_queue_lengths: list
        All three lists store the lengths (amount of customers) of the queues at different times for their respective
            customer types

    """
    def __init__(self, sim_time):
        self.sim_time = sim_time
        self.current_time = 0
        self.event_queue = []

        self.vip_queue = []
        self.elder_queue = []
        self.regular_queue = []

        self.wait_times = []
        self.abandon_count = 0

        self.teller = [Teller("Fast", 2.0), Teller("Medium", 4.0),
                       Teller("Slow", 6.0)]

        self.customer_id = 0

        # Queue length tracking
        self.vip_queue_lengths = []
        self.elder_queue_lengths = []
        self.regular_queue_lengths = []

    def schedule_event(self, time, event_type, customer=None, teller=None):
        """
        Pushes an event to the event heap
        :param time:
            Time at which the event occurs
        :param event_type:
            Which event type is it for
        :param customer:
            The customer Object the event is for
        :param teller:
            the teller Object the event is for
        :return:
            Nothing
        """
        heapq.heappush(self.event_queue, (time, event_type, customer, teller))

    def generate_arrival(self):
        """
        Creates an arrival event based using current time and exponential distribution,
        if the arrival event is within simulation time, push it on the heap
        :return:
            Nothing
        """
        arrival_interval = random.expovariate(1 / 3.0)
        arrival_time = self.current_time + arrival_interval

        if arrival_time <= self.sim_time:
            self.schedule_event(arrival_time, ARRIVAL)

    def get_next_customer(self):
        """
        Assigns a customer to a teller based on the queues
        :return:
            Customer object from a queue if any queue has an object
            else, returns None
        """
        if self.vip_queue:
            return self.vip_queue[0]
        elif self.elder_queue:
            return self.elder_queue[0]
        #will check if priority has an appointment
        elif self.regular_queue:
            appointment = None
            for customer in self.regular_queue:
                if not customer.walk_in:
                    appointment = customer
                    break
            if appointment:
                return appointment
            else:
                #if no appointment (walkin)
                return self.regular_queue[0]
        return None

    def queue_lengths(self):
        """
        Stores the current lengths of the queues into the respective logging list
        :return:
            Nothing
        """
        self.vip_queue_lengths.append(len(self.vip_queue))
        self.elder_queue_lengths.append(len(self.elder_queue))
        self.regular_queue_lengths.append(len(self.regular_queue))

    def assign_free_teller(self):
        """
        Assign Free Teller: Handles the logic to assign a teller to priority customer
        This logic will stop "double booking / Leaving Customer" bug
        preferred teller : VIP = Fast, Elder = Medium, regular = slow
        """

        customer = self.get_next_customer()
        if not customer:
            return  # No customers waiting

        available_tellers = [t for t in self.teller if not t.working]
        if not available_tellers:
            return

        assigned_teller = None

        #assign preferred teller
        if customer.type == "VIP":
            assigned_teller = next((t for t in available_tellers if t.name == "Fast"), None)
        elif customer.type == "Elderly":
            assigned_teller = next((t for t in available_tellers if t.name == "Medium"), None)
        else:  # regular
            assigned_teller = next((t for t in available_tellers if t.name == "Slow"), None)

        # IF preferred teller is busy, use next fastest
        if not assigned_teller:
            assigned_teller = min(available_tellers, key=lambda t: t.service_rate)

        if assigned_teller:
            if customer.type == "VIP":
                self.vip_queue.remove(customer)
            elif customer.type == "Elderly":
                self.elder_queue.remove(customer)
            else:
                self.regular_queue.remove(customer)

        #log queue
        self.queue_lengths()
        #schedules the service start.
        self.schedule_event(self.current_time, SERVICE_START, customer=customer, teller=assigned_teller)

    def handle_arrival(self):
        """
        Handles arrival events by creating a customer with random values,
        then pushes an Abandon and Queue_check event to the event heap for the created customer,
        a teller is tried to be assigned and a new arrival event is scheduled
        :return:
            Nothing
        """
        self.customer_id += 1
        customer_type = random.choice(['VIP', 'Elderly', 'Regular'])
        patience = random.uniform(5, 15)
        walk_in = random.random() > 0.2  # 80% chance of walkins

        customer = Customer(self.customer_id, customer_type, patience, walk_in)

        if customer.type == "VIP":
            self.vip_queue.append(customer)
        elif customer.type == "Elderly":
            self.elder_queue.append(customer)
        else:
            self.regular_queue.append(customer)

        abandon_time = self.current_time + customer.patience
        self.schedule_event(abandon_time, ABANDON, customer=customer)
        # at 75% wait, it will check if needs to queue switch
        check_time = self.current_time + (customer.patience * 0.75)
        self.schedule_event(check_time, QUEUE_CHECK, customer=customer)

        self.queue_lengths()
        self.assign_free_teller()
        self.generate_arrival()

    def queue_check(self, customer):
        """
        Logic for customers to switch queues
        """
        if customer.type != "Regular" or not customer.walk_in:
            return

            # checks if customer is still in the line
        if customer not in self.regular_queue:
            return

            # if elder is empty, regular can move up
        if len(self.elder_queue) == 0:
            # switch
            self.regular_queue.remove(customer)
            self.elder_queue.append(customer)

            # logs the data of the queue switch
            print(f"[{self.current_time:.2f}] Customer ({customer.id}) SWITCHES queue: Regular -> Elderly.")

            # queuelengths
            self.queue_lengths()

            self.assign_free_teller()

    def handle_service_start(self, customer, teller):
        """
        Handles whenever a teller is going to help a customer, Teller is set working and is no longer available
        and teller work data is updated
        Pushes a service_end event to the event heap
        :param customer:
            The customer object that will be helped
        :param teller:
            The teller object that will help the customer object
        :return:
            Nothing
        """
        customer_status = "Appointment" if not customer.walk_in else "Walk-in"
        teller.working = True
        self.wait_times.append(self.current_time)
        print(
            f"[{self.current_time:.2f}] Customer ({customer.id}) [{customer.type}/{customer_status}] STARTS service at teller ({teller.name})")
        end_time = self.current_time + teller.service_rate
        # Added lines to track tellers stats & service rate to track time
        teller.customers_helped += 1
        teller.time_helping += teller.service_rate
        self.schedule_event(end_time, SERVICE_END, customer=customer, teller=teller)

    def handle_service_end(self, customer, teller):
        """
        Sets Teller object to not working and calls assign_free_teller
        :param customer:
            The customer object that was helped
        :param teller:
            The teller object that was working
        :return:
            Nothing
        """
        teller.working = False
        print(f"[{self.current_time:.2f}] Customer ({customer.id}) FINISHES at teller ({teller.name})")
        self.assign_free_teller()

    def handle_abandon(self, customer):
        """
        If Abandon event occurs it removes that customer from the queue it's in
        :param customer:
            Customer to be removed
        :return:
            Nothing
        """
        if customer in self.vip_queue:
            self.vip_queue.remove(customer)
        elif customer in self.elder_queue:
            self.elder_queue.remove(customer)
        elif customer in self.regular_queue:
            self.regular_queue.remove(customer)
        else:
            return

        self.abandon_count += 1
        print(f"[{self.current_time:.2f}] Customer ({customer.id}) has left!")
        self.queue_lengths()

    def run(self):
        """
        Runs the simulation using the event heap and gives the statistics for the different tellers
        :return:
        """
        self.schedule_event(0, ARRIVAL)

        while self.event_queue:
            time, event_type, customer, teller = heapq.heappop(self.event_queue)
            self.current_time = time
            if self.current_time > self.sim_time:
                break

            if event_type == ARRIVAL:
                self.handle_arrival()
            elif event_type == SERVICE_START:
                self.handle_service_start(customer, teller)
            elif event_type == SERVICE_END:
                self.handle_service_end(customer, teller)
            elif event_type == ABANDON:
                self.handle_abandon(customer)
        print("Simulation finished!")
        # Calculates wait times
        if self.wait_times:
            avg_wait = sum(self.wait_times) / len(self.wait_times)
            print(f"Average wait time: {avg_wait:.2f} seconds")
        else:
            print("No customers were served.")

        print("Number of customers who left: ", self.abandon_count)
        #Queue report
        print("\nQueue Length Analysis:")

        def _mean(data):
            return np.mean(data) if data else 0

        print(
            f"VIP Queue: Max Length = {np.max(self.vip_queue_lengths) if self.vip_queue_lengths else 0}, Avg Length = {_mean(self.vip_queue_lengths):.2f}")
        print(
            f"Elderly Queue: Max Length = {np.max(self.elder_queue_lengths) if self.elder_queue_lengths else 0}, Avg Length = {_mean(self.elder_queue_lengths):.2f}")
        print(
            f"Regular Queue: Max Length = {np.max(self.regular_queue_lengths) if self.regular_queue_lengths else 0}, Avg Length = {_mean(self.regular_queue_lengths):.2f}")

        # New lines to calculate teller Utilization
        print("\nTeller Utilization: ")
        for t in self.teller:
            # utilization = (Time Busy) / (Total Simulation Time)
            if self.sim_time > 0:
                utilization = (t.time_helping / self.sim_time) * 100
            else:
                utilization = 0

            print(f"Teller ({t.name}): Helped {t.customers_helped} customers. Utilization: {utilization:.2f}%")


sim = Bank(sim_time=120)
sim.run()
