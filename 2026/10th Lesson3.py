numbers=[]
ask=int(input("Please tell me how many times you want to insert a number:"))
for i in range(ask):
    b=int(input("Please tell me an number"))
    numbers.append(b)
Fahh=numbers[0]
for number in numbers:
    if number > Fahh:
        Fahh=number

print(number)