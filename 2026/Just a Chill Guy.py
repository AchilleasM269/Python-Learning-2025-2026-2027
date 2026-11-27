name="Achilleas"
password="782782"
print("Hello user...Welcome to the system.")
a=input("Please enter your username to continue: ").lower()
b=int(input("Now please enter your Password"))

if a==name and b==password:
    print(f"Welcome {a.title()}")