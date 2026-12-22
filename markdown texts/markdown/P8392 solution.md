# 题意

有 $2n+1$ 种物品，重量分别为 $-n,-n+1,\ldots, n-1,n$。重量为 $i$ 的物品有 $a_i$ 个。

你需要拿走若干物品，使得这些物品重量之和恰好为 $l$。在此基础上，你需要拿尽可能多的物品。

问在物品重量之和恰好为 $l$ 的基础上，你最多能拿多少物品。

数据范围：${\color{red}n\leq 300},l\leq 10^{18},0\leq a_i\leq 10^{12}$

# 题解

因为 $l$ 很大，普通背包跑不动，但背包是丢不掉的，所以考虑压缩背包的大小，从 $l$ 压到 $\text{poly}(n)$ 的范围。

先把超出值域范围的明显不合法的结果判掉，考虑贪心，最 naive 的做法就是先全部拿过来，再逐步扔掉最重/最轻的东西，直到再扔一个当前的总重量就要跨过 $l$ 为止。此时的总重量肯定属于 $[l-n,l+n]$。

设贪心策略中物品 $i$ 保留了 $b_i$ 个。经过上述贪心，与所要结果的差值被压到了 $\Delta=l-\text{sum}_\text{greedy}\in[-n,n]$。在这里做背包 DP，下证值域上限只用开到 $2n^2$ 即可。

<details>
    <summary>证明</summary>

发现当 $\Delta>0$ 的情况与 $\Delta<0$ 的情况相似，所以只证 $\Delta>0$ 的情况。


证：显然最后贪心的结果是存在阈值 $k$，使重量 $<k$ 的物品全部保留，重量 $\geq k$ 的物品全部或部分丢弃。

因为 $\Delta>0$ 时 $k>0$。

先证最优解中不存在一个集合，使可以通过丢弃和拾取一些物品，使总重量不变。反证法，假设存在两个可重集 $A,B$，使拾取物品的集合为 $A$，丢弃的集合为 $B$，所以 $\displaystyle\sum_{w\in A}w=\sum_{w\in B}w$，因为拾取的物品重量 $\geq k$，丢弃的 $\leq k-1$，所以拾取的物品每件重量都肯定高于丢弃的，所以有 $|A|<|B|$，即物品变少，去掉后变优，与最优解矛盾，故肯定不存在这样的集合。

由一维 Steinitz 引理，可将这些操作重排使每个前缀和均属于 $[-n,n]$。所以不同的前缀和至多有 $2n+1$ 个，所以整个序列长度至多为 $2n$ （$pre_0=0$），又单个物体重量 $\leq n$，所以值域开到 $[-2n^2,2n^2]$ 即可。
</details>

dp 数组两维的大小分析好了，实现即可。我的代码写了二进制拆分。

复杂度：$\mathcal O(n^3\log n)$。

<details>
    <summary>代码</summary>

```cpp
#include <bits/stdc++.h>
using namespace std;
#define int long long
template<typename T>
struct Vector
{
    int siz;//[-siz,siz]
    vector<T>val;
    Vector():siz(0),val(1){}
    Vector(int siz):siz(siz),val(siz<<1|1){}
    T& operator[](const int i){return val[i+siz];}
    const T& operator[](const int i)const{return val[i+siz];}
};
signed main()
{
#ifndef ONLINE_JUDGE
    // freopen("debug.txt","w",stderr);
#endif
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n,l;
    cin>>n>>l;
    int ulim=0,dlim=0;
    Vector<int>a(n);
    for(int i=-n;i<=n;++i)
    {
        cin>>a[i];
        if(i>=0)ulim+=a[i]*i;
        if(i<=0)dlim+=a[i]*i;
    }
    Vector<int>b=a;
    if(l>ulim||l<dlim)return cout<<"impossible\n",0;
    int now=ulim+dlim;
    int tot=0;
    if(now>l)
    {
        int dif=now-l;
        for(int i=n;i>=1;--i)
        {
            if(dif<=0)break;
            int w=i;
            int cur=min(dif/w,a[i]);
            if(cur*w<dif&&cur!=b[i])++cur;
            b[i]-=cur;
            now-=cur*w;
            dif-=cur*w;
        }
    }
    else 
    {
        int dif=l-now;
        for(int i=-n;i<=-1;++i)
        {
            if(dif<=0)break;
            int w=-i;
            int cur=min(dif/w,a[i]);
            if(cur*w<dif&&cur!=b[i])++cur;
            b[i]-=cur;
            now+=cur*w;
            dif-=cur*w;
        }
    }
    int lim=n*n*4;
    vector<int>dp(lim+1,-1e18);
    auto add=[&](int v,int w,int c)->void
    {
        if(c<=0||w==0)return;
        c=min(c,n<<1);
        vector<pair<int,int>>obj;
        for(int k=1;c>0;c-=k,k<<=1)
        {
            k=min(k,c);
            obj.emplace_back(k*v,k*w);
        }
        if(w>0)
        {
            for(auto& [V,W]:obj)
                for(int i=lim;i>=W;--i)
                    dp[i]=max(dp[i],dp[i-W]+V);
        }
        else 
        {
            for(auto& [V,W]:obj)
            for(int i=0;i-W<=lim;++i)
                dp[i]=max(dp[i],dp[i-W]+V);
        }
    };
    int offset=2*n*n;
    dp[offset]=0;
    for(int i=-n;i<=n;++i)
    {
        if(i==0)continue;
        add( 1, i,a[i]-b[i]);
        add(-1,-i,b[i]);
    }
    int tar=l-now;
    int pos=offset+tar;
    if(pos>=0&&pos<=lim&&dp[pos]>-1e9)
    {
        int res=a[0];
        for(int i=-n;i<=n;++i)
            if(i)res+=b[i];
        cout<<res+dp[pos]<<'\n';
    }
    else cout<<"impossible\n";
}
```
</details>