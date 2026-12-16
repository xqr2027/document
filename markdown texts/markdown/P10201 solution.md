## 题意

给你一个网格图，每个格子由有权值，你可以在网格图中朝上下左右移动。设一条路径中经过的各点的权值分别为 $c_1,c_2,\cdots,c_k$，则这条路径的权值为 

$$
val_p=\overline{c_1c_2\dots c_n}\mod {\textcolor{red}{1145141}}
$$

$q$ 次操作，若 $op=1$ 则为单点修改权值，否则为查询是否存在路径 $p:s\to t$，使 $val_p=v$。

## 题解

令 $P=1145141$。

看到猎奇的模数，觉得和模数的性质有关，考虑用数论方法分析一下。

分类讨论：

### 情况 $0$：特殊情况 $1$

定义特殊情况 $1$ 为不联通的情况。

没啥好说的，`cout<<"No\n"` 即可。

### 情况 $1$：特殊情况 $2$

定义特殊情况 $2$ 为：棋盘中只有不超过两种数字且黑白染色后相同颜色的格子数字相等的情况。

例：
```
1212
2121
1212
2121 

```
发现在这种情况下，你走的路径上的权值必然形如 $a\to b\to a\to b\cdots$，它的权值非常好写，是形如

$$
W_i=(100W_{i-1}+c)\bmod1145141
$$

的形式。其中 $c=10a+b$。

易证它在模意义下成环，但暴力找是 $\mathcal O(L_{\text{cycle}})\approx5\times 10^5$ 的，非常不优美。继续推导。令 $W$ 的不动点为 $w=-\frac c{99}$，则有

$$
\begin{aligned}
W_i&\equiv 100W_{i-1}+c\\
W_i-w&\equiv 100W_{i-1}+c-w\\
W_i-w&\equiv 100W_{i-1}-100w\\
\end{aligned}
$$

令 $Y_i=W_i-w$，则有 $Y_i=100Y_{i-1}$。这个可以轻易预处理，在连通块为特殊情况时可以 $\mathcal O(1)$ 判断答案。

### 情况 $2$：一般情况

定义一般情况：……就是除了特殊情况之外的情况。

根据打表，猜测一个非常强的性质：这个情况下的答案均为 `Yes`。

证：因为不是特殊情况，所以存在

```
ab
bc
```
（$a\neq c$）的四个格子在当前连通块中。构造路径 $p:s\to A\cdots C\to t$，且 $\cdots$ 部分长度为 $K$。

因为 $s\to A$ 与 $C\to t$ 的权值恒定，故 $W_p$ 能取遍 $\iff$ $W_{A\to C}$ 能取遍。

因为 $\gcd(10,P)=1$，所以 $W_p$ 能取遍 $\iff$ $p'=A\to C$ 的路径权值能取遍。

构造路径 $p'=\overline{b?b?b?b?b?\cdots b?b}$，$?\in\{a,c\}$，现在只要证明 $W_{p'}$ 能取遍即可。

设路径 $p'':\overline{bababababa\cdots bab}$，权值为 $W_{p''}$。所以只需要证明 $W_{p''}-W_{p'}$ 能取遍即可。不妨设 $p'$ 中的 $?$ 有至少 $(P-1)^2$ 个。

因为 $100^{P-1}\equiv 1\mod P$，所以凡位置模 $P-1$ 等于 $0$ 的数位权均为 $10^r$（$L_{suf}$ 为 $B\to t$ 路径长度，$r$ 为某个常数）。若要凑 $\Delta$ 为 $q$ 的路径只要在 $q(c-a)^{-1}10^{-r}$ 个位置上把 $a$ 换成 $c$ 即可。综上所述，结论成立。

所以我们有了一个强力的结论：其他情况的答案一定为 `Yes`。

现在只需要把各种情况分出来即可。

因为允许离线，考虑线段树分治 $+$ 可撤销并查集。这里需要维护：

1.  连通性（情况 $0$）
2.  每个连通块是否特殊（情况 $1/2$）

其他就是线段树分治板子，拍上去就好了。

<details>
    <summary>代码</summary>

```cpp
#include<bits/stdc++.h>
using namespace std;
#define int long long
constexpr int mod=1145141;
int n,m,q;
inline int col(int u){return (u/m+u%m)&1;}
constexpr int INF=0x3f3f3f3f3f3f3f3f;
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
vector<int>inv;
vector<int>vis;
int inv99;
void init()
{
    inv.assign(mod,1);
    for(int i=2;i<mod;++i)inv[i]=(mod-mod/i)*inv[mod%i]%mod;
    vis.assign(mod,0);
    for(int x=1;!vis[x];x=x*100%mod)vis[x]=1;
    inv99=qpow(mod-99,mod-2);
}
struct UnionFind
{
    vector<int>fa;
    vector<int>siz;
    vector<int>mask0;
    vector<int>mask1;
    vector<int>act;
    vector<int>dig;
    struct state
    {
        int u,r,siz;
        int mask,act;
    };
    UnionFind()=default;
    void init(int n)
    {
        fa.assign(n+1,0);
        siz.assign(n+1,1);
        mask0.assign(n+1,0);
        mask1.assign(n+1,0);
        act.assign(n+1,0);
        dig.assign(n+1,-1);
        iota(fa.begin(),fa.end(),0ll);
    }
    vector<state>stk;
    int find(int x)
    {
        while(fa[x]!=x)x=fa[x];
        return x;
    }
    void merge(int u,int v)
    {
        u=find(u),v=find(v);
        if(u==v)return;
        if(siz[u]<siz[v])swap(u,v);
        stk.emplace_back(~v,u,siz[u],mask0[u]|mask1[u]<<10,act[u]);
        fa[v]=u,siz[u]+=siz[v];
        mask0[u]|=mask0[v];mask1[u]|=mask1[v],act[u]+=act[v];
    }
    int getsnap(){return stk.size();}
    void rollback(int snap)
    {
        while((int)stk.size()>snap)
        {
            auto t=stk.back();stk.pop_back();
            if(t.u>=0)dig[t.u]=-1;
            else 
            {
                t.u=~t.u;
                fa[t.u]=t.u,siz[t.r]=t.siz;
            }
            mask0[t.r]=t.mask&1023,mask1[t.r]=t.mask>>10;
            act[t.r]=t.act;
        }
    }
    bool check(int a,int b){return find(a)==find(b);}
    void update_set(int u,int d)
    {
        dig[u]=d;
        int r=find(u);
        stk.emplace_back(u,r,0,mask0[r]|mask1[r]<<10,act[r]);
        if(col(u))mask1[r]|=1<<d;
        else mask0[r]|=1<<d;
        ++act[r];
        int x=u/m,y=u%m;
        if(x>=1 &&dig[u-m]!=-1)merge(u,u-m);
        if(x+1<n&&dig[u+m]!=-1)merge(u,u+m);
        if(y>=1 &&dig[u-1]!=-1)merge(u,u-1);
        if(y+1<m&&dig[u+1]!=-1)merge(u,u+1);
    }
    bool solvespecial(int s,int t,int v,int r)
    {
        int cs=col(s),ct=col(t);
        int a=dig[s],b=__builtin_ctz(cs?mask0[r]:mask1[r]);
        int w0,c;
        if(cs==ct)w0=a,c=10*b+a;
        else w0=c=10*a+b;
        w0%=mod,c%=mod;
        int w=c*inv99%mod;
        int u0=(w0-w+mod)%mod,u=(v-w+mod)%mod;
        if(u0==0)return u==0;
        return u!=0&&vis[u*inv[u0]%mod];
    }   
    bool answer(int s,int t,int v)
    {
        int rs=find(s);
        if(rs!=find(t))return false;
        if(act[rs]==1)return v==dig[s];
        if(__builtin_popcount(mask0[rs])<=1&&__builtin_popcount(mask1[rs])<=1)
            return solvespecial(s,t,v,rs);
        return true;
    }
};
UnionFind dsu;
#define ls (p<<1)
#define rs (p<<1|1)
#define mid ((l+r)>>1)
vector<vector<pair<int,int>>>node;
struct modify{int op,s,t,v;};
vector<modify>modi;
void assign(int n)
{
    node.assign(n<<2,{});
}
void update(int p,int l,int r,int s,int t,int val,int dig)
{
    if(s>t)return;
    if(s<=l&&r<=t)return node[p].emplace_back(val,dig),void();
    if(s<=mid)update(ls,l,mid,s,t,val,dig);
    if(t> mid)update(rs,mid+1,r,s,t,val,dig);
}
vector<int>ans;
void dfs(int p,int l,int r)
{
    int snap=dsu.getsnap();
    for(auto& [val,dig]:node[p])dsu.update_set(val,dig);
    if(l==r)
    {
        if(modi[l].op==2)ans[l]=dsu.answer(modi[l].s,modi[l].t,modi[l].v);
    }
    else dfs(ls,l,mid),dfs(rs,mid+1,r);
    dsu.rollback(snap);
}
signed main()
{
    #ifdef _WIN32
    freopen("qbu.in","r",stdin);
    #endif
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int richer_zhu_ling;// 题目要求定义的变量
    cin>>n>>m>>q>>richer_zhu_ling;
    vector<int>pre(n*m);
    for(int i=0;i<n;++i)
    {
        string str;cin>>str;
        for(int j=0;j<m;++j)pre[i*m+j]=str[j]=='#'?-1:str[j]-'0';
    }
    modi.assign(q+1,{0,0,0,0});
    vector<vector<pair<int,int>>>event(n*m);
    for(int t=1;t<=q;++t)
    {
        int op;cin>>op;
        if(op==1)
        {
            int x,y;char c;
            cin>>x>>y>>c,--x,--y;
            event[x*m+y].emplace_back(t,c=='#'?-1:c-'0');
            modi[t]={1,0,0,0};
        }
        else 
        {
            int sx,sy,tx,ty,v;
            cin>>sx>>sy>>tx>>ty>>v;
            --sx,--sy,--tx,--ty;
            modi[t]={2,sx*m+sy,tx*m+ty,v%mod};
        }
    }
    dsu.init(n*m);
    assign(q);
    ans.assign(q+1,0);
    init();
    for(int u=0;u<n*m;++u)
    {
        int cur=pre[u],st=1;
        for(auto& [tim,col]:event[u])
        {
            if(col==cur)continue;
            if(cur!=-1&&st<=tim-1)update(1,1,q,st,tim-1,u,cur);
            cur=col,st=tim;
        }
        if(cur!=-1&&st<=q)update(1,1,q,st,q,u,cur);
    }
    dfs(1,1,q);
    for(int t=1;t<=q;++t)
        if(modi[t].op==2)cout<<(ans[t]?"Yes":"No")<<'\n';
}

```
</details>