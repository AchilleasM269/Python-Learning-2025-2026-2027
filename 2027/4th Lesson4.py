a = int(input("Please give me a number: "))
b = int(input("Now give me another number: "))
c = input("Now give me a symbol: ")

def Calculate(x,y,e):
    if e=="+":
        print(x+y)
    elif e=="*":
        print(x*y)
    elif e=="-":
        print(x-y)
    elif e=="/":
        print(x/y)
    else:
        print("That is not a valid symbol")
Calculate(a,b,c)