numbers=[]
Hello=[]
for i in range(5):
    a=int(input("Please tell me an number: "))
    numbers.append(a)

for i in range(5):
    if numbers[0] < 10:
        Hello.append(numbers[0])
    numbers.remove(numbers[0])

print(Hello)

