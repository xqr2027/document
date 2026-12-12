# 题意

给定一个长为 $n$ 的序列 $a$，第 $i$ 个元素的颜色为 $a_i$，每次可以删去一个颜色全部相同的子串，一个子串被删除后后面的序列会向前移动（如 $1,1,2,3,3$ 删除 $[2,2]$ 后变为 $[1,1,3,3]$），现在要求删空原序列，求有多少种不同的操作序列？答案对 $10^9+7$ 取模。

数据范围：$n\leq 50,a_i\leq n$。

# 题解

一眼区间 dp，考虑设计状态。定义 $f_{l,r,k}$ 为用恰好 $k$ 步把区间 $[l,r]$ 删空的方案数。显然有 $f_{i,i,1}=1,f_{i,i-1,0}=1$，记录 $k$ 的原因是两块互不影响的区域的操作顺序可以任意交错。

发现还是不好转移，再定义 $g_{l,r,k}$ 在 $a_l=a_r$ 的且不动两个端点的情况下用 $k$ 步让区间 $[l,r]$ 只剩下颜色 $a_l$ 的方案数。显然有 $g_{i,i,0}=1$。

接下来考虑转移。

## 对 $f$ 的转移

考虑左端点 $l$ 是被谁删掉的，定义 $p$ 为把 $a_l$ 删去那一步的右端点，枚举所有满足 $l\leq p\leq r$ 且 $a_l=a_p$ 的 $p$，它由操作序列唯一确定，可以拿来分类。把删除的过程看作三步：

1. 清场：把 $[l,p]$ 中间的所有异色点清除掉，用 $k_1$ 步，共 $g_{l,p,k_1}$ 种方案；
2. 删除：用 $1$ 步删除 $[l,p]$；
3. 清理：用 $k_2$ 步删除 $[p+1,r]$，方案数 $f_{p+1,r,k_2}$。

令总步数为 $k=k_1+k_2+1$，发现操作 $3$ 的操作可以自由穿插在操作 $1,2$ 中，所以在转移时还有一个系数 $\displaystyle\binom{k}{k_2}$。

所以转移式为 

$$
f_{l,r,k}=\sum_{\substack{l\leq p\leq r\\ a_p=a_l}}\sum_{k_1+k_2=k-1}g_{l,p,k_1}\times f_{p+1,r,k_2}\times\binom{k}{k_2}
$$

## 对 $g$ 的转移

记剩余未删的在区间 $[l+1,r-1]$ 中的值为 $a_l$ 的集合为 $S$，一共用了 $k$ 步，分类讨论：

 - $S=\varnothing$，方案数即为 $f_{l+1,r-1,k}$。
 - $S\neq\varnothing$，记未删的最靠左的下标为 $p$，则 $[l+1,p-1]$ 被删空，$[p,r]$ 还有剩余，方案数分别为 $f_{l+1,p-1,k_1}$ 和 $g_{p,r,k_2}$，转移方程

这里两端互不相干，系数为 $\displaystyle\binom{k}{k_1}$

$$
g_{l,r,k}=f_{l+1,r-1,k}+\sum_{\substack{l<p<r\\a_p=a_l}}\sum_{k_1+k_2=k}f_{l+1,p-1,k_1}\times g_{p,r,k_2}\times\binom{k}{k_1}
$$

答案即为 $\displaystyle\sum f_{1,n,k}$，实现即可。复杂度 $\mathcal O(n^5)$。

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
    mod_int inv()
    {
        mod_int a=*this;
        int b=mod-2;
        mod_int res=1;
        while(b)
        {
            if(b&1)res=res*a;
            a=a*a;
            b>>=1;
        }
        return res;
    }
};
using mint=mod_int<1000000007>;
vector<mint>fac;
vector<mint>inv;
void init(int n)
{
    fac.assign(n+1,1);
    inv.assign(n+1,1);
    for(int i=1;i<=n;++i)fac[i]=fac[i-1]*i;
    inv[n]=fac[n].inv();
    for(int i=n;i>=1;--i)inv[i-1]=inv[i]*i;
}
mint binom(int n,int m)
{
    if(n<m)return 0;
    return fac[n]*inv[m]*inv[n-m];
}
mint f[100][100][100];
mint g[100][100][100];
signed main()
{
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin>>n;
    init(n);
    vector<int>a(n+1);
    for(int i=1;i<=n;++i)cin>>a[i];
    for(int i=1;i<=n+1;++i)
        f[i][i][1]=f[i][i-1][0]=g[i][i][0]=1;
    for(int l=2;l<=n;++l)
        for(int i=1,j=l;j<=n;++i,++j)
            for(int k=0;k<=l;++k)
            {
                for(int p=i;p<=j;++p)
                {
                    if(a[p]!=a[i])continue;
                    for(int k1=0,k2=k-1;k1<=p-i;++k1,--k2)
                        f[i][j][k]+=g[i][p][k1]*f[p+1][j][k2]*binom(k,k2);
                }
                if(a[i]!=a[j])continue;
                g[i][j][k]+=f[i+1][j-1][k];
                for(int p=i+1;p<j;++p)
                {
                    if(a[p]!=a[i])continue;
                    for(int k1=0,k2=k;k1<=p-i;++k1,--k2)
                        g[i][j][k]+=f[i+1][p-1][k1]*g[p][j][k2]*binom(k,k1);
                }
            }
    mint ans=0;
    for(int i=1;i<=n;++i)ans+=f[1][n][i];
    cout<<ans;
}

```
</details>