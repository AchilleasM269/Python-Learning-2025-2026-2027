class Restaurant:
    """A simple attempt to represent a resturant."""
    def __init__(self,name,cuisine):
        """Initiallize name and cuisine"""
        self.name = name
        self.cuisine = cuisine
        self.customer_number = 0

    def open(self):
        print(f"{self.name} is now open!")

    def read_customer_number(self):
        print(f"Today we have served {self.customer_number} customers")

    def increase_customer_number(self):
        self.customer_number += 1
    
my_restaurant = Restaurant("Olive Garden", "Pasta")

for i in range(9):
    my_restaurant.increase_customer_number()

my_restaurant.read_customer_number()
my_restaurant.open()