s='aaaabbbabababacbabcabacabdbacbadbedbfebabdbade'
ans=0
st=set()
lft=0
for ri in range(len(s)):
    while(s[ri] in st):
        st.remove(s[lft])
        lft += 1
    st.add(s[ri])
    ans = max(ans,ri-lft+1)
print(ans)