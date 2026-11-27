Database=['George','Alex','Stefanos','Dimitris','Maria','Ioanna','Melina','Melita','Konstantinos']
Friends=[]

Ask=int(input("Please tell me how many friends you want to add to the list: "))

for i in range(Ask):
    a=input("Now please tell me a name to add: ")

    if a not in Database:
        Database.insert(0,a)
    else:
        print("That name is already on the list")

print("Your new Database is\n",Database)