arr=[3,2,3,5,3,4,5,5,8]
k=2
ws=sum(arr[:k])
ms = ws
for i in range(k,len(arr)):
    ws = ws + arr[i]-arr[i-k]
    ms = max(ms,ws)
print(ms)