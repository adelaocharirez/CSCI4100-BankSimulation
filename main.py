import heapq
import random
import simpy
import numpy as np

ARRIVAL = 0
SERVICE_START = 1
SERVICE_END = 2
ABANDON = 3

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


class Customer:
    def __init__(self, customer_id, customer_type, patience):
        self.id = customer_id
        self.type = customer_type
        self.patience = patience


class Bank(object):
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

    def schedule_event(self, time, event_type, customer=None, teller=None):
        heapq.heappush(self.event_queue, (time, event_type, customer, teller))

    def generate_arrival(self):
        arrival_interval = random.expovariate(1 / 3.0)
        arrival_time = self.current_time + arrival_interval

        if arrival_time <= self.sim_time:
            self.schedule_event(arrival_time, ARRIVAL)

    def get_next_customer(self):
        if self.vip_queue:
            return self.vip_queue.pop(0)
        elif self.elder_queue:
            return self.elder_queue.pop(0)
        elif self.regular_queue:
            return self.regular_queue.pop(0)
        return None

    def get_free_teller(self):
        for t in self.teller:
            if not t.working:
                return t
        return None

    def handle_arrival(self):
        self.customer_id += 1
        customer_type = random.choice(['VIP', 'Elderly', 'Regular'])
        patience = random.uniform(5, 15)

        customer = Customer(self.customer_id, customer_type, patience)

        if customer.type == "VIP":
            self.vip_queue.append(customer)
        elif customer.type == "Elderly":
            self.elder_queue.append(customer)
        else:
            self.regular_queue.append(customer)

        abandon_time = self.current_time + customer.patience
        self.schedule_event(abandon_time, ABANDON, customer=customer)

        teller = self.get_free_teller()
        if teller:
            self.schedule_event(self.current_time, SERVICE_START, customer=customer, teller=teller)

        self.generate_arrival()

    def handle_service_start(self, customer, teller):
        if customer not in self.vip_queue + self.elder_queue + self.regular_queue:
            return print(f'Customer {customer.id} has left!')

        if customer.type == "VIP":
            self.vip_queue.remove(customer)
        elif customer.type == "Elderly":
            self.elder_queue.remove(customer)
        else:
            self.regular_queue.remove(customer)

        teller.working = True
        self.wait_times.append(self.current_time)
        print(f"[{self.current_time:.2f}] Customer ({customer.id}) STARTS service at teller ({teller.name})")
        end_time = self.current_time + teller.service_rate
        self.schedule_event(end_time, SERVICE_END, customer=customer, teller=teller)

    def handle_service_end(self, customer, teller):
        teller.working = False
        print(f"[{self.current_time:.2f}] Customer ({customer.id}) FINISHES at teller ({teller.name})")

        next_customer = self.get_next_customer()
        if next_customer:
            self.schedule_event(self.current_time, SERVICE_START, customer=next_customer, teller=teller)

    def handle_abandon(self, customer):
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

    def run(self):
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
        print(f"Average wait time: {sum(self.wait_times) / len(self.wait_times): .2f} seconds")
        print("Number of customers who left: ", self.abandon_count)


sim = Bank(sim_time=120)
sim.run()
