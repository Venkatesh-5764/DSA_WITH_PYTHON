arr=[1,2,1,5,1,3,2]
ws=0
sum=7
left = 0
ml=0

for i in range(len(arr)):
    ws=ws+arr[i]
    while ws > sum:
        ws -= arr[left]
        left += 1
    if(ws==sum):
        cl=i-left+1
        if cl>ml:
            ml=cl
            st=left
            en=i
print(arr[st:en+1])




