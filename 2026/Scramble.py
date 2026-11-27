Words=["apple","pineapple","banana","computer"]

a=input("Tell me a summer fruit: ")

if a in Words:
    print("Nice catch...You pass")

else:
    b=input("Wrong word. Do you want to play again?: ").lower()
    if b=="yes":
        print("Okay.Let me play that again")

        Words2=["microwave","air fryer","computer","television"]

        a2=input("Tell me a home appliance: ").lower()

        if a2 in Words2:
            print("You are on a strike!!!")
        else:
            print("It's your unlucky day O.O")
    else:
        print("Okay. Goodbye")