words2=[]
words=[]
b=int(input("How many words do you want?: "))
for i in range(b):
    a=input("Please tell me a word: ")
    words.append(a)
for i in range(b):
    if len(words[0]) > 1 and words[0][0]==words[0][-1]:
        words2.append(words[0])
        words.remove(words[0])
print(words2)