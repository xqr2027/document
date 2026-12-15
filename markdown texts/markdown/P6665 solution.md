# 题意

给定一个 $n$ 个点的森林，每个连通块的根节点定义为该连通块中编号最小的点，Alice 和 Bob 轮流操作，每回合选择一个未被删除的点 $u$，删除 $u$ 与 $u$ 所在连通块的根节点的路径上的所有点。若一个回合开始时森林被删空了，则当前回合的玩家输。问谁有必胜策略？

**多组数据**，测试点数 $T\leq 10$，$n\leq 10^5$。

# 题解

前置知识：SG 函数，字典树 Trie。

看到公平组合游戏的必胜策略，想到 SG 函数。

因为各个连通分量之间是不相关的，所以整个森林的 SG 函数即为 $\displaystyle\bigoplus_T\text{SG}(T)$。所以考虑分别求出每个连通分量的 SG 函数。

对于一棵树的 SG 函数，定义 $S(T)$ 为树 $T$ 进行一次操作后的所有后继的 SG 函数值的集合。由 SG 函数的定义，有 $\text{SG}(u)=\text{mex}(S(u))$。考虑如何求出 $S(u)$。

分类讨论。

## 叶子节点

当前状态的后继只有空树，因为空树的 SG 值为 $0$，所以当前节点的 SG 值为 $1$；

## 非叶节点

$u$ 不是叶节点，则至少有一个儿子节点，定义 

$$
\text{all}=\bigoplus_{v\in\text{son}(u)}\text{SG}(v)
$$

继续分类讨论。

1. 若删去的节点为根节点，则后继状态为 $u$ 的儿子变成一堆独立的子树，贡献为 $\text{all}$，即把 $\text{all}$ 加入 $S(u)$；
2. 否则，不妨设被删去的点位于 $u$ 的某个子节点 $v$ 的子树中。此时 $u$ 与 $v$ 均在删除路径上，而 $v$ 的兄弟子树不受影响，它们贡献的 SG 值为 $\text{all}\oplus SG(v)$（即"去掉 $v$ 后，其余兄弟的异或和"）。$v$ 的子树内部因本次删除产生的后继 SG 值恰好遍历集合 $S(v)$。因此，$v$ 的子树对 $S(u)$ 的贡献为：

$$
\big\{x\oplus(\text{all}\oplus\text{SG}(v))\big|x\in S(v)\big\}
$$

即将 $S(v)$ 中所有元素整体异或上 $\text{all}\oplus\text{SG}(v)$ 后，并入 $S(u)$。$S(u)$ 就求好了，进而 $\text{SG}(u)$ 也求好了，最后判断整体的 SG 函数是否为 $0$ 即可。

发现暴力维护这个操作是 $\mathcal O(n^2)$ 的，会获得大大的 TLE，发现这个过程可以用 01-Trie 维护，具体的，我们要维护三个操作：

 - 全局 $\text{xor}$：若异或值的第 $\text{bit}$ 为 $1$，则交换左右儿子并打懒标记；
 - 合并：和线段树合并本质相同，不讲；
 - 求 $\text{mex}$：在 Trie 上二分出第一个为空的位置即可。

于是就做好了，时空复杂度均为 $\mathcal O(n\log V)$，$V=10^5$。

<details>
    <summary>代码</summary>

```cpp
#include<bits/stdc++.h>
using namespace std;
#define int long long
#define isleaf(u) !node[u].to[0]&&!node[u].to[1]
struct node_t
{
    int to[2];
    int tag;
    int siz;
    node_t():to{0,0},tag(0),siz(0){}
};
vector<int>bin;
vector<node_t>node(1);
int newnode()
{
    if(!bin.empty())
    {
        int p=bin.back();
        bin.pop_back();
        return p;
    }
    node.emplace_back();
    return node.size()-1;
}
void delnode(int p)
{
    if(!p)return;
    node[p]=node_t();bin.emplace_back(p);
}
void pushup(int p)
{
    if(isleaf(p))return node[p].siz=(p!=0),void();
    node[p].siz=node[node[p].to[0]].siz+node[node[p].to[1]].siz;
}
void apply_xor(int p,int v)
{
    if(!p)return;
    node[p].tag^=v;
}
void pushdown(int p,int dep)
{
    if(!p||dep<0)return;
    if(node[p].tag)
    {
        int& tag=node[p].tag;
        if(tag>>dep&1)swap(node[p].to[0],node[p].to[1]);
        apply_xor(node[p].to[0],tag);
        apply_xor(node[p].to[1],tag);
        tag=0;
    }
}
void insert(int rt,int val)
{
    vector<int>tmp;
    for(int i=20;i>=0;--i)
    {
        int k=val>>i&1;
        pushdown(rt,i);
        if(!node[rt].to[k])
        {
            int p=newnode();    
            node[rt].to[k]=p;
        }
        tmp.emplace_back(rt);
        rt=node[rt].to[k];
    }
    node[rt].siz=1;
    for(int i=20;i>=0;--i)pushup(tmp[i]);
}
int merge(int u,int v,int dep)
{
    if(!u||!v)return u|v;
    pushdown(u,dep),pushdown(v,dep);
    node[u].to[0]=merge(node[u].to[0],node[v].to[0],dep-1);
    node[u].to[1]=merge(node[u].to[1],node[v].to[1],dep-1);
    pushup(u);
    delnode(v);
    return u;
}
int mex(int rt)
{
    int res=0;
    for(int i=20;i>=0;--i)
    {
        pushdown(rt,i);
        int ls=node[rt].to[0];
        int rs=node[rt].to[1];
        if(node[ls].siz!=(1<<i))rt=ls;
        else res|=1<<i,rt=rs;
    }
    return res;
}
void update_xor(int rt,int x)
{
    apply_xor(rt,x);
}
void init()
{
    node.resize(1);
    bin.clear();
}
void solve()
{
    init();
    int n,m;
    cin>>n>>m;
    vector<vector<int>>gra(n+1);
    for(int i=1,u,v;i<=m;++i)
    {
        cin>>u>>v;
        gra[u].emplace_back(v);
        gra[v].emplace_back(u);
    }
    vector<int>vis(n+1);
    vector<int>sg(n+1);
    vector<int>rt(n+1);
    for(int i=1;i<=n;++i)rt[i]=newnode();
    auto dfs=[&](auto&& self,int u,int f)->void
    {
        vis[u]=true;
        int all=0;
        for(int v:gra[u])
        {
            if(v==f)continue;
            self(self,v,u);
            all^=sg[v];
        }
        for(int v:gra[u])
        {
            if(v==f)continue;
            apply_xor(rt[v],all^sg[v]);
            rt[u]=merge(rt[u],rt[v],20);
        }
        insert(rt[u],all);
        sg[u]=mex(rt[u]);
    };
    int ans=0;
    for(int i=1;i<=n;++i)
    {
        if(vis[i])continue;
        dfs(dfs,i,0);
        ans^=sg[i];
    }
    cout<<(ans?"Alice":"Bob")<<'\n';
}
signed main()
{
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int T;cin>>T;
    while(T--)solve();
}

```
</details>

