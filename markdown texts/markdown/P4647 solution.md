# 题意

给定 $n$ 根旗杆，第 $i$ 根旗杆高度为 $h_i$，需要挂 $k_i$ 面旗帜。定义一面旗帜的代价为其后面的旗杆上同高度的旗帜数。求所有可能的挂旗帜的方案中所有旗帜代价和的最小值。、

数据范围：$n,h_i,k_i\leq 10^5$。

# 题解

令高度为 $i$ 的旗帜有 $s_i$ 面，则这个高度的总贡献为 $0+1+\cdots+(s_i-1)=\dfrac{1}{2}s_i(s_i-1)$。所以发现总代价和旗杆顺序没有关系。令 $f(x)=\dfrac 12x(x-1)$，则总代价即为 $\displaystyle\sum_i{f(i)}$。不难发现 $s$ 的分布越平均，总的答案越小。

考虑贪心。先证存在最优解使 $s$ 单调不增。

<details>
    <summary>证明</summary>

反证法，假设最优解中存在 $i>j$ 使 $s_i>s_j$。

显然因为 $s_i\neq s_j$，所以存在一根柱子使他的高度 $i$ 挂了旗帜而高度 $j$ 没有。因为 $i$ 能挂，所以这根柱子高度不小于 $i$，也就不小于 $j$，从而可以把这根柱子上高度为 $i$ 的旗帜下放使其高度为 $j$。

此时 $s_i\gets s_i-1$，$s_i$ 的贡献减少了 $s_i-1$，而 $s_j\gets s_j+1$，贡献增加了 $s_j$，所以对于任意一个结果序列 $s$，总可以进行一系列操作使 $s$ 单调不增且答案不增。$\square$

</details>

显然，先处理矮柱子比先处理高柱子不劣，因为可以操作的空间更大一些，所以按 $h$ 升序排列柱子。

因为存在最优解满足 $s$ 不增，所以它的任意前缀也满足这个性质。考虑增量更新，按 $h$ 升序加入至当前答案中。因为要使 $s$ 尽量平均，所以每次选取最小的 $k$ 个满足 $i\leq h$ 的 $s_i$ 加上 $1$ 即可（因为无法把旗帜挂在高度大于 $h$ 的点）。

## $\mathcal O(n\log n+nH)$ 做法

因为 $s$ 数组不增，所以每次选取最小的 $s_i$ 加上 $1$ 相当于给区间 $[h-k+1,h]$ 加上 $1$。但加了之后可能单调性就被破坏了，还要维护单调性。

令 $s$ 中值为 $s_{h-k+1}$ 的极长连续段为 $[l,r]$，长度为 $len=r-l+1$，则在区间 $[r+1,h]$ 直接加上 $1$，把原来在 $[h-k+1,r]$ 的加法平移至 $[l,r-(h-k+1)+l]$ 即可保证单调性。实现时暴力找出 $l,r$ 即可，期望得分 $89$ 分。

<details>
    <summary>代码</summary>

注释中是暴力找前 $k$ 小的代码。

```cpp
#include <bits/stdc++.h>
using namespace std;
#define int long long
signed main()
{
#ifndef ONLINE_JUDGE
    freopen("debug.txt","w",stderr);
#endif
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin>>n;
    vector<pair<int,int>>a(n+1);
    int lim=0;
    for(int i=1;i<=n;++i)cin>>a[i].first>>a[i].second,lim=max(lim,a[i].first);
    sort(a.begin()+1,a.end());
    vector<int>sum(lim+1);
    for(int i=1;i<=n;++i)
    {
        auto cmp=[&](const pair<int,int>& a,const pair<int,int>& b)->bool
        {
            if(a.first!=b.first)return a.first<b.first;
            return a.second<b.second;
        };
        auto& [h,k]=a[i];
        int val=sum[h-k+1];
        int l=h-k+1,r=h-k+1;
        while(l>=2&&sum[l-1]==val)--l;
        while(r <h&&sum[r+1]==val)++r;
        for(int j=r+1;j<=h;++j)sum[j]++;
        // k-(h-r)=k+r-h;
        // l+k+r-h-1
        for(int j=l;j<=l+k+r-h-1;++j)sum[j]++;
        // vector<pair<int,int>>all;
        // for(int j=1;j<=h;++j)
        //     all.emplace_back(sum[j],j);
        // nth_element(all.begin(),all.begin()+k-1,all.end(),cmp);
        // for(int j=0;j<k;++j)
        //     sum[all[j].second]++;
        // for(int j=h-k+1;j<=h;++j)
        //     sum[j]++;
        // cerr<<h<<'\t'<<k<<'\t'<<':';
        // for(int j=1;j<=lim;++j)cerr<<sum[j]<<" \n"[lim==j];
    }
    int ans=0;
    for(int i=1;i<=lim;++i)ans+=sum[i]*(sum[i]-1)/2;
    cout<<ans<<'\n';
}
```
</details>

## $\mathcal O(n\log n+n\log H)$ 做法

把之前解法中的区间加用 BIT 维护，找 $l,r$ 改为 BIT 上倍增即可，期望得分 $100$ 分。

<details>
    <summary>代码</summary>

```cpp
#include <bits/stdc++.h>
using namespace std;
#define int long long
struct BIT
{
    vector<int>bit;
    BIT(int n):bit(n+1){bit[0]=n;}
    void add(int x,int v){for(;x<=bit[0];x+=x&-x)bit[x]+=v;}
    int query(int x){int res=0;for(;x;x^=x&-x)res+=bit[x];return res;}
    int find(int v,int lim)
    {
        int res=0,sum=0;
        int st=__lg(bit[0])+1;
        for(int j=st;j>=0;--j)
        {
            int nxt=res+(1<<j);
            if(nxt>lim)continue;
            if(sum+bit[nxt]>v)sum+=bit[nxt],res|=1<<j;
        }
        return res;
    }
    void range_add(int l,int r){add(l,1);if(r!=bit[0])add(r+1,-1);}
};
signed main()
{
#ifndef ONLINE_JUDGE
    freopen("debug.txt","w",stderr);
#endif
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin>>n;
    vector<pair<int,int>>a(n+1);
    int lim=0;
    for(int i=1;i<=n;++i)cin>>a[i].first>>a[i].second,lim=max(lim,a[i].first);
    sort(a.begin()+1,a.end());
    // vector<int>sum(lim+1);
    BIT bit(lim+1);
    for(int i=1;i<=n;++i)
    {
        auto& [h,k]=a[i];
        int val=bit.query(h-k+1);
        int l=bit.find(val,h)+1;
        int r=bit.find(val-1,h);
        bit.range_add(r+1,h);
        bit.range_add(l,l+k+r-h-1);
        // int val=sum[h-k+1];
        // int l=h-k+1,r=h-k+1;
        // while(l>=2&&sum[l-1]==val)--l;
        // while(r <h&&sum[r+1]==val)++r;
        // for(int j=r+1;j<=h;++j)sum[j]++;
        // for(int j=l;j<=l+k+r-h-1;++j)sum[j]++;
    }
    int64_t ans=0;
    for(int i=1;i<=lim;++i)
    {
        int u=bit.query(i);
        ans+=1ll*u*(u-1)/2;
    }
    cout<<ans<<'\n';
}
```
</details>