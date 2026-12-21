# 题意

有 $n$ 个区间，第 $i$ 个区间为 $[l_i,r_i]$。

你可以在区间之间跳跃。当你在第 $x$ 个区间上时，你可以跳到一个覆盖右端点 $r_x$ 的区间 $y$ 上，即从 $x$ 能跳到 $y$ 当且仅当 $r_x \in [l_y,r_y]$。

有 $q$ 次询问，每次你一开始在第 $s_i$ 个区间，你需要跳到第 $t_i$ 个区间。你需要输出你至少需要跳多少次。如果不能跳到，输出 `impossible`。

数据范围：$n\leq 10^5$。

# 题解

正着做不好做，考虑从终点往回跳的过程。

考虑贪心，从 $T$ 往 $S$ 退，每次跳到可以跳到的最左边的点一定不劣。即对当前区间 $i$，令其父亲为

$$
fa(i)=\arg\min_{j}\{\,l_j \mid r_j\in[l_i,r_i]\,\}.
$$

<!-- <details>
<summary>贪心正确性证明</summary>



</details> -->

把每个区间向它的父亲连边，得到一坨森林。注意 $i$ 自己一定在候选集合里（$r_i\in[l_i,r_i]$），若查到的最优就是 $i$ 本身，则 $i$ 是树根，不连边。发现对 $r$ 排序后对于区间 $i$，满足 $r_j\in[l_i,r_i]$ 的合法区间一定是一个连续区间，所以可以二分出左右边界再建树，复杂度 $\mathcal O(n\log n)$。

于是求答案相当于：从 $T$ 沿父亲往上爬，找到第一个覆盖点 $r_S$ 的祖先 $x$，答案即 $\operatorname{dist}(T,x)+1$。

看到在树上往上跳，考虑树剖。先把树重链剖分，对于单次查询，可以在路径上的每一条重链上都做一遍二分，单次 $\mathcal O(\log n)$，共 $\mathcal O(\log n)$ 条链，复杂度为 $\mathcal O(\log^2n)$，能过但要卡常。又发现每条重链上是否有答案仅需 $\mathcal O(1)$ 判断链顶是否合法，所以其实只要做一遍二分，判定无答案时直接上跳即可，复杂度 $\mathcal O(\log n)$。

所以总复杂度为 $\mathcal O(n\log n)+\mathcal O(q\log n)=\mathcal O((n+q)\log n)$

<details>
    <summary>代码</summary>

```cpp
#include <bits/stdc++.h>
using namespace std;
#define int long long
struct segment
{
    int l,r,id;
    segment()=default;
    segment(int l,int r,int id):l(l),r(r),id(id){}
    bool operator<(const segment& b)const
    {
        if(r!=b.r)return r<b.r;
        return l<b.l;
    }
};
struct SegmentTree
{
    #define ls (p<<1)
    #define rs (p<<1|1)
    #define mid ((l+r)>>1)
    struct node_t
    {
        int pos,val;
        node_t():pos(-1),val(-1){}
        node_t(int pos,int val):pos(pos),val(val){}
        bool empty()const{return pos==-1&&val==-1;}
        node_t operator+(const node_t& b)const
        {
            const node_t& a=*this;
            if(a.empty())return b;
            if(b.empty())return a;
            if(a.val<=b.val)return a;
            return b;
        }
    };
    vector<node_t>node;
    void assign(int n){node.assign(n<<2,{});}
    void build(int p,int l,int r,const vector<int>& a)
    {
        if(l==r)return node[p]=node_t(l,a[l]),void();
        build(ls,l,mid,a),build(rs,mid+1,r,a);
        node[p]=node[ls]+node[rs];
    }
    node_t query(int p,int l,int r,int s,int t)
    {
        if(s<=l&&r<=t)return node[p];
        if(t<=mid)return query(ls,l,mid,s,t);
        if(s> mid)return query(rs,mid+1,r,s,t);
        return query(ls,l,mid,s,t)+query(rs,mid+1,r,s,t);
    }
    #undef ls
    #undef rs
    #undef mid
};
signed main()
{
#ifndef ONLINE_JUDGE
    freopen("debug.txt","w",stderr);
#endif
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n,q;
    cin>>n>>q;
    vector<segment>seg(n);
    int tim=0;
    for(auto& [l,r,id]:seg)cin>>l>>r,id=tim++;
    sort(seg.begin(),seg.end());
    vector<int>a(n);
    vector<int>pos(n);
    for(int i=0;i<n;++i)pos[seg[i].id]=i;
    for(int i=0;i<n;++i)a[i]=seg[i].l;
    SegmentTree tr;tr.assign(n);
    tr.build(1,0,n-1,a);
    vector<vector<int>>gra(n);
    vector<int>in(n);
    {   
        for(int i=0;i<n;++i)
        {
            auto [L,R,idx]=seg[i];
            int lo=lower_bound(seg.begin(),seg.end(),L,
                    [](const segment& s,int v){return s.r<v;})-seg.begin();
            int hi=upper_bound(seg.begin(),seg.end(),R,
                    [](int v,const segment& s){return v<s.r;})-seg.begin();
            if(lo>=hi) continue;
            auto [pos,val]=tr.query(1,0,n-1,lo,hi-1);
            if(pos==i)continue;
            gra[pos].emplace_back(i);
            in[i]++;
        }
    }   
    vector<int>top(n,-1);
    vector<int>son(n,-1);
    vector<int>siz(n,-1);
    vector<int>dep(n,-1);
    vector<int>fa(n,-1);
    auto dfs1=[&](auto&& self,int u)->void
    {
        siz[u]=1;
        for(int v:gra[u])
        {
            fa[v]=u;
            dep[v]=dep[u]+1;
            self(self,v);
            siz[u]+=siz[v];
            if(son[u]==-1||siz[v]>siz[son[u]])son[u]=v;
        }
    };
    int idx=-1;
    vector<int>dfn(n,-1);
    vector<int>rnk(n,-1);
    auto dfs2=[&](auto&& self,int u,int t)->void
    {
        ++idx;
        dfn[u]=idx;
        rnk[idx]=u;
        top[u]=t;
        if(son[u]!=-1)self(self,son[u],t);
        for(int v:gra[u])
        {
            if(v==son[u])continue;
            self(self,v,v);
        }
    };
    for(int i=0;i<n;++i)
    {
        if(in[i])continue;
        dep[i]=0;
        dfs1(dfs1,i);
        dfs2(dfs2,i,i);
    }
    auto calc=[&](int s,int t)->int
    {
        if(seg[s].r>seg[t].r)return -1;
        if(s==t)return 0;
        if(seg[s].r>=seg[t].l)return 1;
        int res=0,u=t;
        while(u!=-1)
        {
            int T=top[u];
            if(seg[T].l>seg[s].r)
            {
                if(fa[T]==-1)return -1;
                res+=dep[u]-dep[fa[T]];
                u=fa[T];
                continue;
            }  
            int l=dfn[T],r=dfn[u];
            int ans=-1;
            while(l<=r)
            {
                int mid=(l+r)>>1;
                int tmp=rnk[mid];
                if(seg[tmp].l<=seg[s].r)ans=tmp,l=mid+1;
                else r=mid-1;
            }
            return res+dep[u]-dep[ans]+1;
        }
        return -1;
    };
    while(q--)
    {
        int s,t;
        cin>>s>>t;
        --s,--t;
        s=pos[s],t=pos[t];
        int res=calc(s,t);
        if(res==-1)cout<<"impossible\n";
        else cout<<res<<'\n';
    }
}

```
</details>