import time
print("Hello")
time.sleep(2)
print("I am your Virtual Assistant...")
time.sleep(1)
print("To continue you must enter the secret keyword")
time.sleep(1)
a=input("Enter the secret Keyword: ")

if a=="pineapple":
    print("Hello Achilleas,you now have full access")
    time.sleep(2)
    print("Ask me a math calculation...")
    math=int(input("Tell me the first number"))
    math2=int(input("Tell me the second number"))
    print("The answer is",math+math2)
    
elif a=="apple":
    print("Hello George,you now have full access")
    time.sleep(2)
    print("Ask me a math calculation...")
    math3=int(input("Tell me the first number"))
    math4=int(input("Tell me the second number"))
    print("The answer is",math3+math4)
else:
    print("Wrong Keyword.System Locked")
