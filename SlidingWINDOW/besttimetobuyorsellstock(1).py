prices=[1,2,3,6,3,5]
maxprofit=0
minprice=float('inf')
# for i in range(0,len(prices)):
#     for j in range(i,len(prices)-1):
#         maxprofit=max(maxprofit,prices[j+1]-prices[i])
# print(maxprofit)
# --------------------o(n2) approach
for p in prices:
    if(p<minprice):
        minprice=p
    else:
        maxprofit=max(maxprofit,p-minprice)

print(maxprofit)