# 题意

给定一个 $n$ 点 $m$ 边的图，点 $i$ 有一个权值 $s_i$ 和颜色 $c_i$，初始 $c_i=i$。定义 $c_i$ 的价值为

$$
V(c)=\sum_{c_i=c}s_i
$$

再定义一次操作为选定两个相邻的点 $u,v$，若 $V(c_u)\geq V(c_v)$，则使 $c_v=c_u$。现要用若干次操作使所有 $c_i$ 相同，输出一个 01 串，第 $i$ 位为 $1$ 代表存在操作序列使最后所有的 $c_i$ 均为 $i$。

数据范围：$n,m\leq 2\times 10^5,s_i\leq 10^9$。

# 题解

发现一个性质：无论何时，同色的点一定构成一个连通块。于是颜色为 $c$ 的点数就是颜色为 $c$ 的连通块的大小。而因为又有类似连通块合并的操作，所以想到用并查集来维护。

具体的，初始每个点都是一个独立的连通块，按大小升序排序。考虑一种类似 Kruskal 重构树的思路，每次加入一个点 $u$，检查 $u$ 的所有邻居 $v$，若 $v$ 已经被加入过就将 $v$ 所在连通块的根接在 $u$ 下面。这样就得到了一棵满足父节点权值 $\geq$ 子节点权值的树。

然后 dfs 一遍求出子树和 $\text{siz}_u$，这个 $\text{siz}_u$ 代表的就是把子树中所有点都合并后的连通块大小，此时只需要判断 $\text{siz}_u$ 是否小于 $s_{fa[u]}$ 即可，如果小于，则说明 $u$ 把它能吃的所有点都吃掉仍比父亲小，无法继续向上走，否则若可以一路走到根节点则说明可以成为答案。这个也可以通过一次 dfs 解决。

所以就求出了所有点是否可以成为答案，输出即可。复杂度为建树 $\mathcal O(n\log n+n\alpha(n))$，dfs 复杂度 $\mathcal O(n)$，故总复杂度 $\mathcal O(n\log n+n\alpha(n))$。

<details>   
    <summary>代码</summary>

```cpp
#include <bits/stdc++.h>
using namespace std;
// using ll=long long;
#define int long long
struct UnionFind
{
    vector<int>fa;
    UnionFind(int n):fa(n+1){for(int i=1;i<=n;++i)fa[i]=i;}
    int find(int x){return fa[x]==x?x:fa[x]=find(fa[x]);}
    void merge(int u,int v)
    {
        u=find(u),v=find(v);
        if(u==v)return;
        fa[u]=v;
    }
    bool check(int u,int v){return find(u)==find(v);}
};
signed main()
{
    freopen("debug.txt","w",stderr);
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n,m;
    cin>>n>>m;
    vector<vector<int>>gra(n+1);
    vector<int>s(n+1);
    for(int i=1;i<=n;++i)cin>>s[i];
    for(int i=1,a,b;i<=m;++i)
    {
        cin>>a>>b;
        gra[a].emplace_back(b);
        gra[b].emplace_back(a);
    }
    vector<int>ord(n+1);
    iota(ord.begin(),ord.end(),0ll);
    sort(ord.begin(),ord.end(),[&](int i,int j){return s[i]<s[j];});
    vector<vector<int>>tr(n+1);
    vector<int>vis(n+1);
    UnionFind dsu(n);
    for(int i=1;i<=n;++i)
    {
        int u=ord[i];
        for(int v:gra[u])
        {
            if(dsu.check(u,v)||!vis[v])continue;
            int rv=dsu.find(v);
            tr[u].emplace_back(rv);
            tr[rv].emplace_back(u);
            dsu.fa[rv]=u;
        }
        vis[u]=true;
    }
    int cnt=0,rt=0;
    for(int i=1;i<=n;++i)
    {
        if(dsu.find(i)==i)
            if(rt==0)rt=i;
            else return cout<<string(n,'0'),0;
    }
    vector<int>siz(n+1);
    auto dfs1=[&](auto&& self,int u,int f)->void
    {
        siz[u]=s[u];
        for(int v:tr[u])
        {
            if(v==f)continue;
            self(self,v,u);
            siz[u]+=siz[v];
        }
    };
    vector<bool>ans(n+1);
    auto dfs2=[&](auto&& self,int u,int f)->void
    {
        ans[u]=true;
        for(int v:tr[u])
        {
            if(v==f)continue;
            if(s[u]<=siz[v])self(self,v,u);
        }
    };
    dfs1(dfs1,rt,0);
    dfs2(dfs2,rt,0);
    for(int i=1;i<=n;++i)cout<<ans[i];
}


```
</details>