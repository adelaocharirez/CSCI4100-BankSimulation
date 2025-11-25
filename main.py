# customer_type = ['VIP', 'Elderly', 'Regular']


class Teller(object):
    """
    Represents a Bank Teller

    Attributes:
        server_rate: float
            Long it takes server a customer
        working: bool
            Indicates if the Teller is working (True)/able to server a customer (False)
        customers_helped: int
            How many customers this Teller has helped
        time_helping: float
            The total time the Teller has been working/helping a customer

    """
    def __init__(self, server_rate):
        """
        Constructs a Teller object

        :param server_rate:
            Sets the rate at which the Teller is working/helping a single customer
        """
        self.server_rate = server_rate
        self.working = False
        self.customers_helped = 0
        self.time_helping = 0.0


class Customer(object):
    """
    Represents a Customer

    Attributes:
        walkin: bool
            Indicates whether is walkin (True) or has an appointment (False)
        customer_type: str
            Indicates what type of customer this Customer is
        wait_time: float
            How long the customer will wait before leaving
    """
    def __init__(self, walkin, customer_type, wait_time):
        self.walkin = walkin
        self.customer_type = customer_type
        self.wait_time = wait_time


vip = []
elderly = []
regular = []


