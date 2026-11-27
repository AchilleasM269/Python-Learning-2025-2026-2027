Calculation=input("Tell me what calculation should I do(Use *,/,+ or -): ")
number1=int(input("Tell me the first number: "))
number2=int(input("Tell me the second number: "))

if Calculation=="+":
    print(f"The answer is {number1+number2}")
elif Calculation=="-":
    print(f"The answer is {number1-number2}")
elif Calculation=="*":
    print(f"The answer is {number1*number2}")
elif Calculation=="/":
    print(f"The answer is {number1/number2}")
else:
    print("Then what calculation do you want me to do???????")