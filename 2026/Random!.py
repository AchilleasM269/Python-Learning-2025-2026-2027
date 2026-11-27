Numbers=[]

for i in range(5):
    a=input("PLease tell me an number: ")
    Numbers.append(a)

result=1

for number in Numbers:
    result*=number

print(result)