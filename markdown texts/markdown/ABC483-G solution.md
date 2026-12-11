# 题意

给定整数 $N$，$K$。保证这些整数满足 $K\leq\dfrac N2$。

对于 $(1,2,3,\dots,N)$ 的排列 $P=(P_1,P_2,\dots,P_N),Q=(Q_1,Q_2,\dots,Q_N)$ ，定义 $f(P,Q)$ 如下：
> 有 $N$ 个人参加了 $2$ 场比赛，分别是比赛 A 和比赛 B，参赛者编号为 $1$ 至 $N$ 。参赛者 $i(1\leq i\leq N)$ 在比赛 A 中排名第 $P_i$，在比赛 B 中排名第 $Q_i$。
>
> 现在按照以下 $2$ 种方法，从这 $N$ 个人中选出 $2K$ 个人：
>
> - 方法 $1$：先选出比赛 A 中名次最靠前的 $K$ 个人。然后从尚未入选的 $N-K$ 个人中，选出比赛 B 中名次最靠前的 $K$ 个人。
> - 方法 $2$：先选出比赛 B 中名次最靠前的 $K$ 个人。然后从尚未入选的 $N-K$ 个人中，选出比赛 A 中名次最靠前的 $K$ 个人。
>
> 令 $f(P,Q)$ 表示通过方法 $1$ 选中、但没有通过方法 $2$ 选中的人数。

一共有 $N!^2$ 对排列 $(P,Q)$ ，它们都是 $(1,2,3,\dots,N)$ 的排列。求所有排列对对应的 $f(P,Q)$ 之和，答案对 $998244353$ 取模。

数据范围：$2\leq N\leq 10^6,K\leq \dfrac N2$。

# 题解

直接求解好像没有什么好方法，考虑求出 $f(P,Q)$ 的期望 $E$，最后再乘以 $N!^2$。

令 $A$ 为 $P$ 中排名前 $K$ 的人组成的集合，即 $\{x|P_x\leq K\}$，$B$ 为 $Q$ 中排名前 $K$ 的人的集合，$C=A\cap B$，即两场比赛均在前 $K$ 人中的集合，$c=|C|$，$S_1,S_2$ 分别为方案 $1,2$ 选出的集合。

先分析 $S_1$：
1. 先选 $K$ 人，即 $A$；
1. 再在剩余的 $N-K$ 人中选 $K$ 人：

    - 先把 $B$ 中剩余的 $K-c$ 人选出（因为已有 $c$ 人在 $A$ 中）；
    - 再在剩余的 $N-K-(K-c)$ 人中选按 $Q$ 排名靠前的 $c$ 人，这个集合记为 $C_1$；

所以 $S_1=A\cup B\cup C_1$，同理有 $S_2=A\cup B\cup C_2$。

所以在 $S_1$ 中却不在 $S_2$ 中的元素数量是 $|S_1\setminus S_2|$，所以 $f(P,Q)=|S_1\setminus S_2|$。又因为 $A\cup B$ 中的元素同时在 $S_1$ 与 $S_2$ 中，所以 $f(P,Q)=|C_1\setminus C_2|=|C_1|-|C_1\cap C_2|=c-|C_1\cap C_2|$。

设集合 $U=\overline{A\cup B}$ 为 $A\cup B$ 的补集，则有 $|U|=N-|A\cup B|=N-(|A|+|B|-|A\cap B|)=N+c-2K$。

因为 $C_1$ 是 $U$ 中按 $Q$ 排名的前 $c$ 个人，$C_2$ 是 $U$ 中按 $P$ 排名的前 $c$ 个人，且 $P,Q$ 随机，所以 $C_1,C_2$ 都相当于在 $U$ 中随机抽 $c$ 个人组成的子集。

所以 $E\left[|C_1\cap C_2|\big|c\right]=c\times \dfrac {c}{|U|}=\dfrac {c^2}{N+c-2K}$。

所以 $E[f(P,Q)|c]=c-\dfrac {c^2}{N+c-2K}=\dfrac {Nc+c^2-2Kc-c^2}{N+c-2K}=\dfrac{c(N-2K)}{N+c-2K}$，接下来只需计算 $c$ 的分布即可。

固定 $A$，此时相当于 $B$ 从 $N$ 个人中随机选 $K$ 个人。由经典结论有
$$
P(c=k)=\dfrac {\binom{K}{k}\binom{N-K}{K-k}}{\binom{N}{K}}
$$
式中 $\binom{N}{K}$ 是在 $N$ 个人中选 $K$ 个人作为 $A$ 的方案数，$\binom{K}{k}$ 是在 $A$ 中选 $k$ 个人的方案数，$\binom{N-K}{K-k}$ 是在 $N-K$ 个不在 $A$ 中的人中选 $K-k$ 个人的方案数。

所以 
$$
\begin{aligned}
E&=\sum_{k=1}^KP(c=k)E[f(P,Q)|c]\\
&=\sum_{k=1}^K\dfrac {\binom{K}{k}\binom{N-K}{K-k}}{\binom{N}{K}}\dfrac{k(N-2K)}{N+k-2K}\\
\end{aligned}
$$
最终答案即为 $N!^2\times E\ \bmod 998244353$，$\mathcal O(K)$ 模拟即可。

# 完整代码
```cpp
#include<bits/stdc++.h>
using namespace std;
#define int long long
constexpr int maxn=1e6+100;
constexpr int mod=998244353;
int fac[maxn]={1};
int inv[maxn];
inline int qpow(int a,int b)
{
    int res=1;
    while(b)
    {
        if(b&1)res=res*a%mod;
        a=a*a%mod;
        b>>=1;
    }
    return res;
}
inline int inverse(int u)
{
    return qpow(u,mod-2);
}
inline void init()
{
    for(int i=1;i<maxn;++i)fac[i]=fac[i-1]*i%mod;
    inv[maxn-1]=inverse(fac[maxn-1]);
    for(int i=maxn-1;i>=1;--i)inv[i-1]=inv[i]*i%mod;
}
inline int binom(int n,int m)// C_n^m
{
    if(n<0||m<0||m>n)return 0;
    return fac[n]*inv[m]%mod*inv[n-m]%mod;
}
signed main()
{   
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    init();
    int T;
    cin>>T;
    while(T--)
    {
        int N,K;
        cin>>N>>K;
        int ans=0;
        for(int k=1;k<=K;++k)
        {
            int upper=binom(K,k)*binom(N-K,K-k)%mod*k%mod*(N-2*K)%mod;
            int lower=binom(N,K)*(N+k-2*K)%mod;
            int value=upper*inverse(lower)%mod;
            ans+=value;
            if(ans>=mod)ans-=mod;
        }
        ans=ans*fac[N]%mod*fac[N]%mod;
        cout<<ans<<'\n';
    }
}
```