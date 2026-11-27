class Laptop:
    """A simple attempt to represent a Laptop."""

    def __init__(self,ram,gpu,cpu,):
        """Initialize attributes to describe a Laptop."""
        self.ram = ram
        self.gpu = gpu
        self.cpu = cpu

    def get_descriptive_name(self):
        """Return a neatly formatted descriptive name."""
        long_name = f"{self.ram} {self.gpu} {self.cpu}"
        return long_name.title()

Giorgos_laptop = Laptop("Kingston 16GB","RTX 5060","Intel core 4")
print(Giorgos_laptop.get_descriptive_name())

Giannis_laptop = Laptop("G.skill 32GB","RTX 4090","Intel ultra 5")
print(Giannis_laptop.get_descriptive_name())