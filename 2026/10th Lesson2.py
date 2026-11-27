numbers=[]
numbers2=[]
a=int(input("Please tell me how many numbers you want?: "))
for i in range(a):
    b=int(input("Please tell me an number: "))
    numbers.append(b)

for i in range(a):
    c=numbers[0]*2
    numbers2.append(c)
    numbers.remove(numbers[0])

for i in numbers2:
    print(i)