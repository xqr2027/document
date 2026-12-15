<details>
<summary>AI 使用声明</summary>
本文使用 DeepSeek 润色。
</details>

# 题意

给定整数 $N,M,K$，给定 $N$ 个字符串 $S_i$ 与 $M$ 个字符串 $T_j$，定义 $f(i,j)$ 为同时满足以 $S_i$ 为前缀与以 $T_j$ 为后缀的长度为 $K$ 的合法括号序列的数量。求
$$
\sum_{i=1}^N\sum_{j=1}^M f(i,j)\bmod (10^9+7)
$$
的值。

# $S_i$ 与 $T_j$ 相交

设字符串 $s=S_i,t=T_j$，$d$ 为两字符串的相交长度为 $|s|+|t|-K$，则不难发现对于一对 $(s,t)$ 此时的字符串最多只有 $1$ 个。此时两个字符串是合法的当且仅当：

 - $s$ 的长度为 $d$ 的后缀与 $t$ 的长度为 $d$ 的前缀相等；
 - 拼好之后是合法括号串。

暴力 `check` 显然过不了，考虑优化。

设函数 
$$
\text{sgn}(c)=
\begin{cases}
1 & c 为左括号\\
-1 & c 为右括号
\end{cases}
$$
定义平衡度 
$$
b_s=\sum\text{sgn}(s_i)
$$
则一个合法括号串必然满足它的任意长度的前缀的平衡度非负，并且整个字符串的平衡度为 $0$。

设 $s$ 的总平衡度为 $b_s$，重叠部分的平衡度为 $b_{mid}$，则 $t$ 的平衡度就需要为 $b_{mid}-b_s$，在 $s$ 前缀平衡度非负，$t$ 后缀平衡度非正，重叠部分匹配的情况下这也是整个字符串是合法的充要条件。

综上，对于一个字符串 $s$ 和重叠长度 $d$，与它可以拼成合法串的字符串满足：
 
 - 长度为 $K-(|s|-d)=K+d-|s|$；
 - 前缀 hash 值为 $\text{hash}_{s_{mid}}$；
 - 平衡度为 $b_{mid}-b_s$；

在预处理筛去存在前缀平衡度 $<0$ 的 $s$ 与存在后缀平衡度 $>0$ 的 $t$ 后，可以用桶+二分在 $\mathcal O(L\log L)$ 的复杂度维护，而且常数较小。

# $S_i$ 与 $T_j$ 不交

## $\mathcal O(NMK^2)$ 解法

令 $K=2k$。

由经典技巧，把括号序列转化为在平面直角坐标系中的行动：

- 把 `(` 看作向右走一步；
- 把 `)` 看作向上走一步。

则一个括号序列可唯一映射成从 $(0,0)$ 走到 $(k,k)$ 的一条路径。合法括号序列对应一条**不触碰**直线 $y=x+1$ 的路径。

$S_i$ 是前缀，等价于固定了路径开头一段的走法；$T_j$ 是后缀，等价于固定了路径结尾一段的走法。于是问题转化为网格图上数路径条数。

单次可以 $\mathcal O(K^2)$ DP。总复杂度为 $\mathcal O(NMK^2)$，期望得分 $16$。

<details>
<summary>代码</summary>

```cpp
mint solve(int x,int y)
{
    int k=K>>1;
    vector<vector<mint>>dp(k+2,vector<mint>(k+2));
    int sx=0,sy=0,tx=k,ty=k;
    int a=S[x].size();
    int b=T[y].size();
    for(auto c:S[x])
    {
        if(c=='(')sx++;
        else sy++;
        if(sx<sy)return 0;
    }
    for(int i=b-1;i>=0;--i)
    {
        char c=T[y][i];
        if(c=='(')tx--;
        else ty--;
        if(tx<ty)return 0;
    }
    if(sx>k||sy>k||tx<0||ty<0)return 0;
    dp[sx][sy]=1;
    for(int i=sx;i<=tx;++i)
        for(int j=0;j<=i;++j)
        {
            if(i<tx)dp[i+1][j]+=dp[i][j];       // 改：i!=k -> i<tx
            if(j<i&&j<ty)dp[i][j+1]+=dp[i][j];  // 改：i!=j -> j<i&&j<ty
        }
    return dp[tx][ty];
}
```

</details>


## $\mathcal O(K^2)$ 解法

当所有前后缀不重叠时，可以把所有 $S_i$ 对应的源点、所有 $T_j$ 对应的汇点放在同一张网格图上，一次 DP 统计贡献，复杂度为 $\mathcal O(K^2)$。

对于 $|S_i|+|T_j|\ge K$ 的重叠情况，完整串已被前后缀唯一确定，需要单独判断，不能直接合并进一次 DP。

<details>
<summary>代码</summary>
没写。
</details>

---

## $\mathcal O(NM)$ 解法

考虑单步容斥。不触碰 $l:y=x+1$ 的路径数等于总数减去触碰 $l$ 的数量。总数为
$$
\binom{D}{t_x-s_x},
$$
其中
$$
D=(t_x-s_x)+(t_y-s_y).
$$

考虑计算经过 $l$ 的路径数。假设一条路径 $P$ 第一次碰到线是在 $A(t,t+1)$，则可以把在线左下侧的部分整体翻转上去。示意图如下：

![示意图](https://cdn.luogu.com.cn/upload/image_hosting/q0vavfrn.webp)

于是，一条带限制的从 $(s_x,s_y)$ 出发的路径可唯一映射到一条从 $(s_y-1,s_x+1)$ 出发的无限制路径，方案数为
$$
\binom{D}{t_x-s_y+1}.
$$
因此不碰线路径数为
$$
\binom{D}{t_x-s_x}-\binom{D}{t_x-s_y+1}.
$$

对每一对满足 $|S_i|+|T_j|<K$ 的 $(i,j)$，用上述容斥公式 $\mathcal O(1)$ 计算。

因此总复杂度为 $\mathcal O(NM)$，期望得分 $32$。

<details>
<summary>代码</summary>

```cpp
mint solve(int x,int y)
{
    int k=K>>1;
    int sx=0,sy=0,tx=k,ty=k;
    int a=S[x].size();
    int b=T[y].size();
    for(auto c:S[x])
    {
        if(c=='(')sx++;
        else sy++;
        if(sx<sy)return 0;
    }
    for(int i=b-1;i>=0;--i)
    {
        char c=T[y][i];
        if(c=='(')tx--;
        else ty--;
        if(tx<ty)return 0;
    }
    if(sx>k||sy>k||tx<0||ty<0)return 0;
    int D=tx-sx+ty-sy;
    return binom(D,tx-sx)-binom(D,tx-sy+1);
}
```

</details>

---

# 正解

回顾要求的东西，其实就是：给定多个源点 $A$ 与多个汇点 $B$，从源点出发，每次只能向上或向右走，且不能碰到 $l:y=x+1$，求合法路径方案数。

暴力一按覆盖面积 DP，复杂度为 $\mathcal O(S^2)$，其中 $S$ 是覆盖面积；暴力二按点数用容斥公式转移，复杂度为 $\mathcal O(C^2)$，其中 $C$ 是点数。正解用根号分治把二者拼接起来。

设阈值为 $B$，令
$$
L=\sum |S_i|+\sum |T_j|.
$$
取两条分界线
$$
l_1:x+y=B,\qquad l_2:r_x+r_y=B\ (r_x=k+1-x,\ r_y=k-y).
$$
当分界线越界时，直接将其截断到合法区域 $0\le y< x\le k+1$ 内。

按长度分类：

- 对 $|S_i|\le B$ 的源点，从源点暴力 DP 到 $l_1$；
- 对 $|T_j|\le B$ 的汇点，从汇点反向 DP 到 $l_2$；
- 多个 $S_i$ 落到同一坐标时，把重数累加到该点；多个 $T_j$ 落到同一坐标时同理。

在合法区域 $x> y$ 下，$l_1$ 与 $l_2$ 上的有效点数均为 $\mathcal O(B)$，因此短串部分压缩到分界线后只有 $\mathcal O(B)$ 个点。

长度大于 $B$ 的字符串至多有
$$
\mathcal O\left(\frac{L}{B}\right)
$$
个，这些长串点保留原坐标。于是总点数为
$$
n=\mathcal O\left(B+\frac{L}{B}\right).
$$

最后枚举源侧点与汇侧点，用不碰线路径公式
$$
\binom{D}{t_x-s_x}-\binom{D}{t_x-s_y+1}
$$
做 $\mathcal O(1)$ 转移，统计时源点权重与汇点权重相乘。该部分复杂度为 $\mathcal O(n^2)$。

短串 DP 到分界线的复杂度为 $\mathcal O(B^2)$，取 $B=\sqrt L$ 时不交的总复杂度为 $\mathcal O(L)$。

总复杂度为 $\mathcal O(K+L\log L)$。~~这个让一只 qbu 讲去。~~

<details>
<summary>代码</summary>
```cpp
#include<bits/stdc++.h>
#define int long long
using namespace std;
using ull=unsigned long long;
mt19937 rnd(chrono::high_resolution_clock::now().time_since_epoch().count());
constexpr int mod=1e9+7;
struct mint 
{
public:
    mint():val(0){}
    mint(uint64_t a)
    {
        if(a<mod)val=a;
        else val=a%mod;
    }
    mint operator-()const
    {
        mint res;
        res.val=val==0?0:mod-val;
        return res;
    }
    mint operator+(const mint& b)const
    {
        mint res;
        res.val=val+b.val;
        if(res.val>=mod)res.val-=mod;
        return res;
    }
    mint operator-(const mint& b)const
    {
        mint res;
        res.val=val+mod-b.val;
        if(res.val>=mod)res.val-=mod;
        return res;
    }
    mint operator*(const mint& b)const
    {
        mint res;
        res.val=1ull*val*b.val%mod;
        return res;
    }
    mint& operator+=(const mint& b)
    {
        val+=b.val;
        if(val>=mod)val-=mod;
        return*this;
    }
    mint& operator-=(const mint& b)
    {
        val+=mod-b.val;
        if(val>=mod)val-=mod;
        return*this;
    }
    mint& operator*=(const mint& b)
    {
        val=(uint32_t)(1ull*val*b.val%mod);
        return*this;
    }
    friend istream& operator>>(istream& in,mint& a)
    {
        unsigned v;in>>v;
        a=mint(v);
        return in;
    }
    friend ostream& operator<<(ostream& out,const mint& a)
    {
        out<<a.val;
        return out;
    }
    bool operator==(const mint& b)const{return val==b.val;}
    bool operator!=(const mint& b)const{return val!=b.val;}
private:
    unsigned val;
};
mint qpow(mint a,int b)
{
    mint res=1;
    while(b)
    {
        if(b&1)res*=a;
        a*=a;
        b>>=1;
    }
    return res;
}
int c,N,M,K;
constexpr int B=400;
vector<string>S;
vector<string>T;
vector<mint>fac;
vector<mint>inv;
vector<pair<int,int>>inA,inB,mirror;
mint binom(int n,int m)
{
    if(n<0||m<0||m>n)return 0;
    return fac[n]*inv[m]*inv[n-m];
}
mint solve_intersect()
{
    vector<bool>canS(N+1),canT(M+1);
    int k=K/2;
    for(int i=1;i<=N;++i)
    {
        int sx=0,sy=0,b=0,sign=1;
        for(auto c:S[i])
        {
            if(c=='(')++sx,++b;
            else ++sy,--b;
            if(b<0){sign=0;break;}
        }
        if(sign&&sx<=k&&sy<=k)
        {
            canS[i]=1;
            inA.emplace_back(sx+1,sy);
            mirror.emplace_back(sy,sx+1);
        }
    }
    for(int j=1;j<=M;++j)
    {
        int tx=0,ty=0,b=0,sign=1;
        int len=T[j].size();
        for(int i=len-1;i>=0;--i)
        {
            char c=T[j][i];
            if(c=='(')++tx,--b;
            else ++ty,++b;
            if(b<0){sign=0;break;}
        }
        if(sign&&tx<=k&&ty<=k)
        {
            canT[j]=1;
            inB.emplace_back(k-tx+1,k-ty);
        }
    }
    static constexpr ull base=1145141;
    vector<ull>pw(K+1,1);
    for(int i=1;i<=K;++i)pw[i]=pw[i-1]*base;
    vector<vector<pair<int,ull>>>buc(K+1);
    for(int i=1;i<=N;++i)
        if(canS[i])
        {
            int a=S[i].size();
            int bal=0;
            for(auto c:S[i])bal+=(c=='('?1:-1);
            vector<ull>hshS(a+1,0);
            vector<int>suf(a+1);
            for(int j=1;j<=a;++j)hshS[j]=hshS[j-1]*base+(S[i][j-1]=='('?1:2);
            for(int j=1;j<=a;++j)suf[j]=suf[j-1]+(S[i][a-j]=='('?1:-1);
            for(int j=1;j<=a;++j)
            {
                ull hhh=hshS[a]-hshS[a-j]*pw[j];
                int len=K-a+j;
                if(len>=1&&len<=K)buc[len].emplace_back(suf[j]-bal,hhh);
            }
        }
    for(auto& vec:buc)ranges::sort(vec);
    mint res=0;
    for(int i=1;i<=M;++i)
        if(canT[i])
        {
            int b=T[i].size(),bal=0;
            for(auto c:T[i])bal+=(c=='('?1:-1);
            vector<ull>hshT(b+1,0);
            for(int j=1;j<=b;++j)hshT[j]=hshT[j-1]*base+(T[i][j-1]=='('?1:2);
            auto& vec=buc[b];
            for(int d=1;d<=b;++d)
            {
                ull hhh=hshT[d];
                auto lo=lower_bound(vec.begin(),vec.end(),make_pair(bal,hhh));
                auto hi=upper_bound(vec.begin(),vec.end(),make_pair(bal,hhh));
                res+=hi-lo;
            }
        }
    return res;
}
struct node_t
{
    int x,y;
    mint w;
};
vector<node_t>zip(vector<pair<int,int>>input)
{
    ranges::sort(input);
    vector<node_t>res;
    for(auto& [x,y]:input)
    {
        if(!res.empty()&&res.back().x==x&&res.back().y==y)res.back().w+=1;
        else res.emplace_back(x,y,1);
    }
    return res;
}
mint calc(const node_t& a,const node_t& b)
{
    if(b.x<a.x||b.y<a.y)return 0;
    return binom(b.x-a.x+b.y-a.y,b.x-a.x);
}
mint solve_other(const vector<node_t>& in,const vector<node_t>& to)
{
    int k=K/2;
    if(k<B)
    {
        vector<vector<mint>>dp(k+2,vector<mint>(k+2));
        for(auto [x,y,w]:in)dp[x][y]+=w;
        for(int i=1;i<=k+1;++i)
            for(int j=0;j<=k;++j)
            {
                if(i<=j)continue;
                if(i>1)dp[i][j]+=dp[i-1][j];
                if(j>0)dp[i][j]+=dp[i][j-1];
            }
        mint res=0;
        for(auto& [x,y,w]:to)res+=w*dp[x][y];
        return res;
    }
    vector<vector<mint>>dp1(B+2,vector<mint>(B+2));
    vector<vector<mint>>dp2(B+2,vector<mint>(B+2));
    for(auto& [x,y,w]:in)
        if(x+y<=B)dp1[x][y]+=w;
    for(int i=0;i<=B;++i)
        for(int j=0;i+j<=B;++j)
        {
            if(i)dp1[i][j]+=dp1[i-1][j];
            if(j)dp1[i][j]+=dp1[i][j-1];
        }
    for(auto& [x,y,w]:to)
    {
        int u=k+1-x,v=k-y;
        if(u>=0&&v>=0&&u+v<=B)dp2[u][v]+=w;
    }
    for(int i=0;i<=B;++i)
        for(int j=0;j+i<=B;++j)
        {
            if(i)dp2[i][j]+=dp2[i-1][j];
            if(j)dp2[i][j]+=dp2[i][j-1];
        }
    mint ans=0;
    for(int x1=0,y1=B;x1<=B;++x1,--y1)
    {
        if(dp1[x1][y1]==0)continue;
        for(int x2=0,y2=B;x2<=B;++x2,--y2)
        {
            if(dp2[x2][y2]==0)continue;
            ans+=dp1[x1][y1]*dp2[x2][y2]*calc({x1,y1},{k+1-x2,k-y2});
        }
    }
    for(auto& [x,y,w]:in)
    {
        if(x+y<=B)continue;
        int u=k+1-x,v=k-y;
        if(u>=0&&v>=0&&u+v<=B)ans+=w*dp2[u][v];
        else 
        {
            for(int x2=0,y2=B;x2<=B;++x2,--y2)
            {
                if(dp2[x2][y2]==0)continue;
                ans+=w*dp2[x2][y2]*calc({x,y,w},{k+1-x2,k-y2});
            }
        }
    }
    for(auto& [x,y,w]:to)
    {
        int u=k+1-x,v=k-y;
        if(u>=0&&v>=0&&u+v<=B)continue;
        if(x+y<=B)ans+=w*dp1[x][y];
        else 
        {
            for(int x1=0,y1=B;x1<=B;++x1,--y1)
            {
                if(dp1[x1][y1]==0)continue;
                ans+=w*dp1[x1][y1]*calc({x1,y1},{x,y,w});
            }
        }
    }
    for(auto& [x1,y1,w1]:in)
    {
        if(x1+y1<=B)continue;
        for(auto& [x2,y2,w2]:to)
        {
            int u=k+1-x2,v=k-y2;
            if(u>=0&&v>=0&&u+v<=B)continue;
            ans+=w1*w2*calc({x1,y1,w1},{x2,y2,w2});
        }
    }
    return ans;
}
signed main()
{
    #ifdef _WIN32
    freopen("qbu.in","r",stdin);
    #endif
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cin>>c>>N>>M>>K;
    S.assign(N+1,{});
    T.assign(M+1,{});
    fac.assign(K+1,1);
    inv.assign(K+1,1);
    for(int i=1;i<=N;++i)cin>>S[i];
    for(int i=1;i<=M;++i)cin>>T[i];
    for(int i=1;i<=K;++i)fac[i]=fac[i-1]*i;
    inv[K]=qpow(fac[K],mod-2);
    for(int i=K;i>=1;--i)inv[i-1]=inv[i]*i;
    mint part1=solve_intersect();
    auto in1=zip(inA);
    auto in2=zip(mirror);
    auto to=zip(inB);
    mint part2=solve_other(in1,to)-solve_other(in2,to);
    cout<<part1+part2;
}

```
</details>