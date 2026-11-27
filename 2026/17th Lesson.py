List=[]
a=int(input("Please tell me a number: "))
List.append(a)
for i in range(a):
    List.insert(0,List[0]-1)

print(sum(List))