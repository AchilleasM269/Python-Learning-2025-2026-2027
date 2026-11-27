class Dog:
    """A simple attempt to represent a dog"""
    def __init__(self,color,breed,tail):
        """Initialize attributes to describe a dog."""
        self.color = color
        self.breed = breed
        self.tail = tail

    def get_descriptive_name(self):
        """Return a neatly formatted descriptive name."""
        long_name = f"{self.color} {self.breed} {self.tail}"
        return long_name.title()

my_dog = Dog('black','pitbull','short')
print(my_dog.get_descriptive_name())