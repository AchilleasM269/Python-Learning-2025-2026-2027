nums = [13,6,7,9,8,9]
for i in nums: 
    print(i)
for x in nums:
    print(x+1)
for xxx in nums:
    print(xxx*10)


print(sum(nums)/len(nums))
answer = 1
for i in nums:
    answer = answer*i
print(answer)