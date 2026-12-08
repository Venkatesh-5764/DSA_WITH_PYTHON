arr=[2,3,-1,5,-3,2,2,-2,-2]
ml=0
pfsu=0
ssum=8
mp={}
for i in range(len(arr)):
    pfsu=pfsu+arr[i]
    if(pfsu==ssum):
        ml=i+1
    p=pfsu-ssum
    if(p  in mp):
        ml=max(ml,i-mp[p])
    if(pfsu not in mp):
        mp[pfsu]=i
print(ml)

    