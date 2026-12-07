arr=[2,1,5,1,3,2]
s=7
n=len(arr)
left=0
ml=0
ws=0
di={}
for i in range(n):
    ws=ws+arr[i]
    while(ws>s):
        ws=ws-arr[left]
        left=left+1
    if(ws==s):
        ml=max(i-left+1,ml)

    
print(ml)