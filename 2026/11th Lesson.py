numbers=[]

for i in range(5):
    a=int(input("Please tell me a number: "))
    numbers.append(a)

    
b=int(input("Now tell me another number to loop: "))

for i in range(b):
    c=numbers[4]
    numbers.insert(0,c)
    numbers.pop()

print(numbers)    