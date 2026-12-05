l=[4,-2,14,-3,-5]
n=len(l)
ans = float('-inf')
# for i in range(len(l)):
#     for j in range(i,n):
#         cursum=0
#         for k in range(i,j+1):
#             cursum += l[k]
#         ans = max(ans,cursum)
#--------------0(n3) version
# for i in range(len(l)):
#     cursum=0
#     for j in range(i,n):
        
        
#         cursum += l[j]
#         ans = max(ans,cursum)--------------0(n2) version
cursum=l[0]
maxsum=l[0]
for i in range(1,n):
    cursum=max(l[i],cursum+l[i])
    maxsum= max(cursum,maxsum)
print(maxsum)
# --------------0(n) version


