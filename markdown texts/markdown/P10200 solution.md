# 题意

给定长为 $n$ 的序列 $a$ 和参数 $k_1,k_2$，定义序列的权值为

$$
V(S)=
\begin{cases}
+\infty & |S|=1\\
\min\limits_{1\leq i<j\leq |S|} S_i\oplus S_j & \text{otherwise.}
\end{cases}
$$

现要把 $a$ 划分为两个不交序列 $b_1,b_2$，求满足 $V(b_1)\geq k_1\land V(b_2)\geq k_2$ 的划分方案数。

数据范围：$n\leq 2\times10^5$，$1\leq a_i,k_1,k_2\leq 2^{60}$。

# 题解

## $\mathcal O(n^2)$ 解法

引理：若 $a>b>c\geq 1$ 且 $a,b,c\in \mathbb N_+$，则 $a\oplus c>\min(a\oplus b,b\oplus c)$。

<details>
    <summary>证明</summary>

设 $a,c$ 最高的不相同的二进制位为 $\text{bit}$，则 $a$ 的第 $\text{bit}$ 位为 $1$，$c$ 的为 $0$。所以 $a\oplus c$ 的第 $\text{bit}$ 位为 $1$。

因为 $a>b>c$，所以 $b$ 的 $\text{bit}$ 位以上均与 $a,c$ 相同，$\text{bit}$ 位恰与 $a,c$ 中的一个不同。

设 $x\in\{a,c\}$ 且 $x\oplus b$ 的第 $\text{bit}$ 位为 $0$，且因为 $a\oplus b$ 与 $b\oplus c$ 的高位全为 $0$，所以 $\min(a\oplus b,b\oplus c)$ 的第 $\text{bit}$ 位即为 $0$，而 $a\oplus c$ 的第 $\text{bit}$ 为 $1$，所以 $a\oplus c>\min(a \oplus b,b\oplus c)$。
</details>

由引理，先将 $a$ 降序排序并钦定 $a_0=\infty$，因为不相邻两数的异或值必定大于相邻两数的，所以只需要检查相邻两数的异或值是否合法即可。

所以有一个显然的 dp：定义状态 $dp_{i,j}$ 为序列 $b_1$ 以 $a_i$ 结尾且序列 $b_2$ 以 $a_j$ 结尾的方案数，转移时枚举当前数接在哪里即可。有 $\mathcal O(n^2)$ 个状态，单次转移 $\mathcal O(1)$，所以复杂度 $\mathcal O(n^2)$，期望得分 $32$ 分。

<details>
    <summary>代码</summary>

```cpp
#include <bits/stdc++.h>
using namespace std;
#define int long long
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
signed main()
{
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n,k1,k2;
    cin>>n>>k1>>k2;
    vector<vector<mint>>dp(n+1,vector<mint>(n+1));
    vector<int>a(n+1);
    for(int i=1;i<=n;++i)cin>>a[i];
    sort(a.begin()+1,a.end(),greater<>());
    a[0]=0x3f3f3f3f3f3f3f3f;
    dp[1][0]=dp[0][1]=1;
    for(int i=2;i<=n;++i)
    {
        // dp[i][j]：b1 is end with i,b2 is end with j,ways
        for(int j=0;j<i-1;++j)
        {
            if((a[i-1]^a[i])>=k1)dp[i][j]+=dp[i-1][j];
            if((a[i-1]^a[i])>=k2)dp[j][i]+=dp[j][i-1];
            // 接在 i-1 后面
        }
        for(int j=0;j<i-1;++j)
        {
            if((a[i]^a[j])>=k1)dp[i][i-1]+=dp[j][i-1];
            if((a[i]^a[j])>=k2)dp[i-1][i]+=dp[i-1][j];
            // 接在 j 后面
        }
    }
    mint ans=0;
    for(int i=1;i<=n;++i)
        ans+=dp[i][n]+dp[n][i];
    cout<<ans;
}

```
</details>

## $\mathcal O(n\log V)$ 解法

考虑用数据结构优化，把代码中的转移式拿出来：

```cpp 
for(int j=0;j<i-1;++j)
{     
    if((a[i-1]^a[i])>=k1)dp[i][j]+=dp[i-1][j];
    if((a[i-1]^a[i])>=k2)dp[j][i]+=dp[j][i-1];
    // 接在 i-1 后面
}
for(int j=0;j<i-1;++j)
{
    if((a[i]^a[j])>=k1)dp[i][i-1]+=dp[j][i-1];
    if((a[i]^a[j])>=k2)dp[i-1][i]+=dp[i-1][j];
    // 接在 j 后面
}
```

发现第 $9$ 行就是给 $dp_{i,i-1}$ 加上所有满足 $a_i\oplus a_j$ 的 $j$ 的 $dp_{j,i-1}$ 的和，第十行同理，而 $3,4$ 两行就是一个继承关系。

因为我太蒟蒻了，所以对于异或相关的数据结构只会 01-Trie，在每个节点上维护当前子树内所有 $dp$ 值的和，更新时直接插入，对于查询树中满足 $x\oplus \lim\geq k$ 的值的和，分类讨论：

 - 若 $k$ 的当前位为 $1$ 则走 $\lim$ 的当前位的反向节点；
 - 否则，若走反向边，则当前位异或结果为 $1$，已严格大于 $k$，故可直接累加反向子树的总权值和，随后走同向边，继续匹配低位。

查询就好了，最后拿出整棵树的权值和减去空集的贡献即可。

<details>
    <summary>代码</summary>

```cpp
#include <bits/stdc++.h>
using namespace std;
using ll=long long;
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
struct Trie
{
    struct node_t
    {
        int to[2];
        mint sum;
        node_t():to{0,0},sum(0){}
    };
    vector<node_t>node;
    Trie():node(2){}
    int newnode()
    {
        node.emplace_back();
        return node.size()-1;
    }
    void insert(ll val,mint w)
    {
        int rt=1;
        node[rt].sum+=w;
        for(int i=60;i>=0;--i)
        {
            int k=val>>i&1;
            if(!node[rt].to[k])
            {
                int p=newnode();
                node[rt].to[k]=p;
            }
            rt=node[rt].to[k];
            node[rt].sum+=w;
        }
    }
    mint query(ll val,ll lim)
    {
        mint res=0;
        int rt=1;
        for(int i=60;i>=0;--i)
        {
            int bitV=val>>i&1;
            int bitK=lim>>i&1;
            if(!rt)break;
            if(bitK)rt=node[rt].to[bitV^1];
            else 
            {
                res+=node[node[rt].to[bitV^1]].sum;
                rt=node[rt].to[bitV];
            }
        }
        if(rt)res+=node[rt].sum;
        return res;
    }
    mint at(ll val)
    {
        int rt=1;
        for(int i=60;i>=0;--i)
        {
            int k=val>>i&1;
            if(!node[rt].to[k])return 0;
            rt=node[rt].to[k];
        }
        return node[rt].sum;
    }
    mint get(){return node[1].sum;}
};
signed main()
{
    // freopen("debug.txt","w",stderr);
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    ll k1,k2;
    cin>>n>>k1>>k2;
    // vector<vector<mint>>dp(n+1,vector<mint>(n+1));
    vector<ll>a(n+1);
    for(int i=1;i<=n;++i)cin>>a[i];
    sort(a.begin()+1,a.end(),greater<>());
    a[0]=0x3f3f3f3f3f3f3f3fll;
    Trie tr1,tr2;
    // Tr1.at(j) dp[i][j]
    // Tr2.at(j) dp[j][i]
    tr1.insert(a[0],1);
    tr2.insert(a[0],1);
    for(int i=2;i<=n;++i)
    {
        mint val1=tr2.query(a[i],k1);
        mint val2=tr1.query(a[i],k2);
        Trie ntr1=((a[i-1]^a[i])>=k1)?move(tr1):Trie();
        Trie ntr2=((a[i-1]^a[i])>=k2)?move(tr2):Trie();
        ntr1.insert(a[i-1],val1);
        ntr2.insert(a[i-1],val2);
        tr1=move(ntr1);
        tr2=move(ntr2);        
    }
    mint ans=0;
    ans+=tr1.get()-tr1.at(a[0]);
    ans+=tr2.get()-tr2.at(a[0]);
    cout<<ans<<'\n';
    // dp[1][0]=dp[0][1]=1;
    // for(int i=2;i<=n;++i)
    // {
    //     // dp[i][j]：b1 is end with i,b2 is end with j,ways
    //     for(int j=0;j<i;++j)
    //     {
    //         if((a[i-1]^a[i])>=k1)dp[i][j]+=dp[i-1][j];
    //         if((a[i-1]^a[i])>=k2)dp[j][i]+=dp[j][i-1];
    //     }
    //     for(int j=0;j<i;++j)
    //     {
    //         if((a[i]^a[j])>=k1)dp[i][i-1]+=dp[j][i-1];
    //         if((a[i]^a[j])>=k2)dp[i-1][i]+=dp[i-1][j];
    //     }
    // }
    // mint ans=0;
    // for(int i=1;i<=n;++i)
    //     ans+=dp[i][n]+dp[n][i];
    // cout<<ans;
}

```
</details>

