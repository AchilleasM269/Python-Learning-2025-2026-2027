import time

print("Hello, I am Gideon, your private Artificial Intelligence!")
time.sleep(3)

username = input("Enter the username: ").lower()
password = input("Enter the password: ")

def smart_math_mode():
    """Handles operations like 5+3, 7-2, 8*6, 12/3"""
    print("\nWelcome to Smart Math Mode 🧮")
    time.sleep(1)
    expression = input("Type your operation (for example 5+3 or 12 / 4): ").replace(" ", "")
    
    if "+" in expression:
        num1, num2 = expression.split("+")
        result = float(num1) + float(num2)
        print(f"The answer is {result}")
    elif "-" in expression:
        num1, num2 = expression.split("-")
        result = float(num1) - float(num2)
        print(f"The answer is {result}")
    elif "*" in expression:
        num1, num2 = expression.split("*")
        result = float(num1) * float(num2)
        print(f"The answer is {result}")
    elif "/" in expression:
        num1, num2 = expression.split("/")
        if float(num2) == 0:
            print("I can't divide by zero ❌")
        else:
            result = float(num1) / float(num2)
            print(f"The answer is {result}")
    else:
        print("I didn’t find a valid math operator (+, -, *, /)")
    print("\nReturning to main program...")
    time.sleep(2)

if username == "achilleas" and password == "782782":
    time.sleep(2)
    print(f"Hello {username.title()}, welcome to the system!")
    time.sleep(2)
    print("Let's play a fun little game... The odd one out!")
    time.sleep(2)
    print("Let's start!")
    time.sleep(1)
    print("Processing🖥️")
    time.sleep(1)
    
    number1_input = input("Tell me a number (or type 'stop' to quit): ").lower()

    if number1_input == "stop":
        print("Okay chill out...")
        time.sleep(2)
        Rage = input("Do you want to exit the program?: ").lower()
        if Rage == "yes":
            print("Ok I will lowkey stop😊")
            exit()
        else:
            print("Ok I will stop the game...")
            time.sleep(1)
            Gamesecond = input("But do you want me to do another program???: ").lower()
            if Gamesecond in ("yes", "sure"):
                time.sleep(3)
                print("Okay...")
                time.sleep(1)
                print("Let's start... Wait, I'm loading the math system...🖥️")
                time.sleep(3)
                smart_math_mode()
    else:
        number1 = int(number1_input)
        if number1 % 2 == 0:
            print("The number is even")
        else:
            print("The number is odd")

elif username == "george" and password == "67":
    time.sleep(2)
    print(f"Hello {username.title()}, welcome to the system!")
    time.sleep(2)
    print("Let's play a fun little game... The odd one out!")
    time.sleep(2)
    print("Let's start!")
    time.sleep(1)
    print("Processing🖥️")
    time.sleep(1)
    
    number1_input = input("Tell me a number (or type 'stop' to quit): ").lower()

    if number1_input == "stop":
        print("Okay chill out...")
        time.sleep(2)
        Rage = input("Do you want to exit the program?: ").lower()
        if Rage == "yes":
            print("Ok I will lowkey stop😊")
            exit()
        else:
            print("Ok I will stop the game...")
            time.sleep(1)
            Gamesecond = input("But do you want me to do another program???: ").lower()
            if Gamesecond in ("yes", "sure"):
                time.sleep(3)
                print("Okay...")
                time.sleep(1)
                print("Let's start... Wait, I'm loading the math system...🖥️")
                time.sleep(3)
                smart_math_mode()
    else:
        number1 = int(number1_input)
        if number1 % 2 == 0:
            print("The number is even")
        else:
            print("The number is odd")

else:
    time.sleep(2)
    print("Access Denied... Locking System🔒")
