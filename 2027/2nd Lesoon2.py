print("Welcome!")
print("1. Add")
print("2. Sub")
print("3. Mult")
print("4. Div")
Select = int(input("Give me your selection: "))
num1 = int(input("Give me number 1: "))
num2 = int(input("Give me number 2: "))
if Select==1:
    print(num1+num2)
elif Select==2:
    print(num1-num2)
elif Select==3:
    print(num1*num2)
else:
    print(num1/num2)