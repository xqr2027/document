# 题意

给定一堵由 $n$ 个墙组成的围墙，每个墙 $i$ 的高度 $h_i\in\{a_i,b_i\}$，对于所有可能的 $h$ 求最大积水量之和模 $10^9+7$ 的结果。

数据范围：$n\leq 5\times 10^5,1\leq a_i,b_i\leq 10^9,a_i\neq b_i$。

# 题解

拆贡献，对每一位分别考虑，第 $i$ 位在高度 $H$ 有积水等价于

1. $pre_{i-1}\geq H$；
2. $suf_{i+1}\geq H$；
3. $h_i<H$。

令 $w_i$ 为第 $i$ 位满足 $h_i<H$ 的 $h_i$ 的个数，则由容斥原理，前缀合法的方案数即为总方案数减去每个数都小于 $H$ 的方案数，即

$$
P_i=2^{i-1}-\prod_{j=1}^{i-1}w_j
$$

同理可定义

$$
S_i=2^{n-i}-\prod_{j=i+1}^nw_j
$$

所以第 $i$ 位总的方案数即为

$$
\begin{aligned}
\text{cnt}(i)&=P_i\times S_i\times w_i\\
&=\left(2^{i-1}-\prod_{j=1}^{i-1}w_j\right)\left(2^{n-i}-\prod_{j=i+1}^nw_j\right)w_i\\
&=\left(2^{n-1}-2^{n-i}\prod_{j=1}^{i-1}w_j-2^{i-1}\prod_{j=i+1}^nw_j+\dfrac{\prod_{j=1}^nw_j}{w_i}\right)w_i\\
&=2^{n-1}w_i-2^{n-i}\prod_{j=1}^iw_j-2^{i-1}\prod_{j=i}^nw_j+\prod_{j=1}^nw_j
\end{aligned}
$$

所以总贡献即为

$$
\begin{aligned}
f(H)&=\sum_{i=1}^n\text{cnt}(i)\\
&=\sum_{i=1}^n\left(2^{n-1}w_i-2^{n-i}\prod_{j=1}^iw_j-2^{i-1}\prod_{j=i}^nw_j+\prod_{j=1}^nw_j\right)\\
&=2^{n-1}\sum_{i=1}^nw_i-\sum_{i=1}^n2^{n-i}\prod_{j=1}^iw_j-\sum_{i=1}^n2^{i-1}\prod_{j=i}^nw_j+n\prod_{j=1}^nw_j
\end{aligned}
$$

又因为 $w_i=[H<a_i]+[H<b_i]$ 是一个非常适合用扫描线维护的东西，故把所有 $a_i,b_i$ 按值从小到大排序，最后相当于 $\mathcal O(n)$ 次单点修改，线段树维护即可。

<details>
    <summary>代码</summary>
    
```cpp
#include<bits/stdc++.h>
using namespace std;
// #define int long long
template<uint32_t mod>
struct mod_int
{
    static_assert(mod>0, "mod must be positive");
    uint32_t a;
    mod_int():a(0){}
    mod_int(int64_t a):a((a%mod+mod)%mod){}
    mod_int(uint64_t a,bool):a(a){}
    mod_int operator-()const{return a?mod_int(mod-a,true):mod_int(0,true);}
    mod_int operator+(const mod_int& b)const
    {
        uint64_t c=a+b.a;
        if(c>=mod)c-=mod;
        return mod_int(c,true);
    }
    mod_int operator-(const mod_int& b)const
    {
        uint64_t c=a+mod-b.a;
        if(c>=mod)c-=mod;
        return mod_int(c,true);
    }
    mod_int operator*(const mod_int& b)const
    {
        return mod_int(1ull*a*b.a%mod,true);
    }
    mod_int& operator+=(const mod_int& b){return *this=*this+b;}
    mod_int& operator-=(const mod_int& b){return *this=*this-b;}
    mod_int& operator*=(const mod_int& b){return *this=*this*b;}
    bool operator==(const mod_int& b)const{return a==b.a;}
    bool operator!=(const mod_int& b)const{return a!=b.a;}
    friend std::istream& operator>>(std::istream& in,mod_int& b)
    {
        int64_t a;in>>a;
        b=mod_int(a);
        return in;
    }
    friend std::ostream& operator<<(std::ostream& out,const mod_int& b)
    {
        return out<<b.a;
    }
};
using mint=mod_int<1000000007>;
vector<mint>pw;
struct SegmentTree
{
    int n;
    #define ls (p<<1)
    #define rs (p<<1|1)
    #define mid ((l+r)>>1)
    struct node_t
    {
        mint sum;// \sum_{i=1}^n w_i
        mint pre;// \sum_{i=1}^n 2^{n-i}\prod_{j=1}^i w_j
        mint suf;// \sum_{i=1}^n 2^{i-1}\prod_{j=i}^n w_j
        mint mul;// \prod_{i=1}^n w_j
        int len;
        node_t(int k=0):sum(k),pre(k),suf(k),mul(k),len(1){}
		node_t(mint sum,mint pre,mint suf,mint mul,int len):
            sum(sum),pre(pre),suf(suf),mul(mul),len(len){}
        node_t operator+(const node_t& b)const
        {
            const node_t& a=*this;
            return node_t(
                a.sum+b.sum,
                a.pre*pw[b.len]+b.pre*a.mul,
                b.suf*pw[a.len]+a.suf*b.mul,
                a.mul*b.mul,
                a.len+b.len
            );
        }
    };
    vector<node_t>node;
    SegmentTree(int n):n(n),node(n<<2){}
    void build(int p,int l,int r)
    {
        node[p].len=r-l+1;
        if(l==r)return;
        build(ls,l,mid);
        build(rs,mid+1,r);
    }
    void update(int p,int l,int r,int x,int k)
    {
        if(l==r)return node[p]=node_t(k),void();
        if(x<=mid)update(ls,l,mid,x,k);
        else update(rs,mid+1,r,x,k);
        node[p]=node[ls]+node[rs];
    }
    mint query()
    {
        auto& [sum,pre,suf,mul,len]=node[1];
        return pw[n-1]*sum-pre-suf+mul*mint(n);
    }
    #undef ls
    #undef rs
    #undef mid
};
signed main()
{
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin>>n;
    pw.assign(n+1,0);
    pw[0]=1;
    for(int i=1;i<=n;++i)pw[i]=pw[i-1]+pw[i-1];
    vector<int>a(n+1);
    vector<int>b(n+1);
    vector<pair<int,int>>modify;
    for(int i=1;i<=n;++i)cin>>a[i],modify.emplace_back(a[i],i);
    for(int i=1;i<=n;++i)cin>>b[i],modify.emplace_back(b[i],i);
    vector<int>w(n+1);
    SegmentTree tr(n);
    tr.build(1,1,n);
    sort(modify.begin(),modify.end());
    mint ans=0;
    int lst=modify[0].first;
    for(int i=0;i<n<<1;)
    {
        int cur=modify[i].first;
        ans+=tr.query()*(cur-lst);
        while(i<n*2&&modify[i].first==cur)
        {
            int pos=modify[i].second;
            w[pos]++;
            tr.update(1,1,n,pos,w[pos]);
            ++i;
        }
        lst=cur;
    }
    cout<<ans;
}
```

</details>