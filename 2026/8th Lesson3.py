n=[]

for i in range(5):
    a=int(input("Please tell me any number: "))
    n.append(a)

result=1 # If we want to change the calculation to + cahnge 1 to 0

for number in n:
    result*=number # If we want to change the calculation to + change * to +

print(result)