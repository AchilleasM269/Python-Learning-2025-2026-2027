Hallo=[1]
names = []
for i in Hallo:
    name=input("Enter your name: ")
    age=int(input("Enter your age: "))
    if age > 10:
        names.append(name)
    elif age > 20:
        print("You are not on the list")
    else:
        print("You are not on the list.")

for i in names:
    print(f"Hello {i}")