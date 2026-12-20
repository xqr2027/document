# 题意

平面上给定 $n$ 个点，第 $i$ 个点坐标为 $(x_i,y_i)$；给定 $m$ 条线段（墙），第 $i$ 条连接点 $a_i,b_i$，且必平行于 $x$ 轴或 $y$ 轴。保证任意两条线段除端点外不相交、不重合，且任何线段不经过非端点的点。

这些线段把平面划分成若干极大连通区域，记唯一的无界区域为 $F_\infty$。设 $W_t$ 为 $t$ 时刻已被水淹没的区域集合，初始 $W_0=\{F_\infty\}$。每一小时：

1. 删去所有**恰好一侧**属于 $W_t$ 的线段；
2. 令 $W_{t+1}$ 为删完后与 $W_t$ 中区域连通的所有区域。

求最终未被删去的线段。第一行输出其个数 $K$，接下来 $K$ 行输出编号，顺序任意。

数据范围：$2\le n\le 10^5$，$1\le m\le 2n$，$0\le x_i,y_i\le 10^6$。

# 题解

有一个非常简单的思路，求出每个极大连通区域属于的集合 $W_x$，再分别判断线段两侧是否属于一个集合即可。不难发现把原图的对偶图建出来，从外围往里跑最短路，则区域 $i$ 到 $F_\infty$ 的最短路为 $x$ 就代表这个区域属于 $W_x$，最短路易求，考虑建图。

因为边不会过其他点，故先把边当有向边存，一条有向边对应一个节点，代表该有向边右侧的区域。

对每个原图中的点都做一遍极角排序，排序后相邻的两条有向边之间夹着同一个区域，把对应的点连在一起即可。

图就建好了，接下来对每个连通块跑 bfs 就好了。实现时为了方便，每次取最右上角的未做过的点开始 bfs，此时这个点极角排序后的第一条边左侧就是 $F_\infty$，即起点。

复杂度在排序，为 $\mathcal O(n\log n)$。

<details>
    <summary>代码</summary>

```cpp

#include <bits/stdc++.h>
using namespace std;
#define int long long
constexpr int INF=0x3f3f3f3f3f3f3f3f;
struct Vec2
{
    int x,y;
    Vec2()=default;
    Vec2(int x,int y):x(x),y(y){}
    Vec2 operator-(const Vec2& b)const{return Vec2(x-b.x,y-b.y);}
};
int get_quad(Vec2 vec)
{
    auto [x,y]=vec;
    if(x==0&&y==0)  
        throw invalid_argument("The direction of the zero vector is undefined.");
    if(x>0&&y>=0)return 1;
    if(y>0&&x<=0)return 2;
    if(x<0&&y<=0)return 3;
    if(y<0&&x>=0)return 4;
    return -1;
}
bool cmp(const Vec2& a,const Vec2& b)
{
    int g1=get_quad(a),g2=get_quad(b);
    if(g1!=g2)return g1<g2;
    return a.x*b.y>a.y*b.x;
}
signed main()
{
    // freopen("debug.txt","w",stderr);
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    cin>>n;
    vector<Vec2>point(n);
    for(int i=0;i<n;++i)cin>>point[i].x>>point[i].y;
    int m;
    cin>>m;
    vector<vector<pair<int,int>>>gra(n);
    for(int i=0,u,v;i<m;++i)
    {
        cin>>u>>v;--u,--v;
        gra[u].emplace_back(v,i<<1);
        gra[v].emplace_back(u,i<<1|1);
    }
    vector<vector<pair<int,int>>>gra2(m<<1);
    auto addedge=[&](int a,int b,int c)
    {
        gra2[a].emplace_back(b,c);
        gra2[b].emplace_back(a,c);
    };
    for(int u=0;u<n;++u)
    {
        sort(gra[u].begin(),gra[u].end(),[&](auto& a,auto& b)
        {
            return cmp(point[a.first]-point[u],point[b.first]-point[u]);}
        );
        int k=gra[u].size();
        for(int i=0;i<k;++i)
        {
            int e1=gra[u][i].second;
            int e2=gra[u][(i+1)%k].second;
            int f1=e1^1;
            int f2=e2;
            addedge(f1,f2,0);
        }
    }
    for(int i=0;i<m;++i)addedge(i<<1,i<<1|1,1);
    vector<int>ord(n);
    iota(ord.begin(),ord.end(),0ll);
    sort(ord.begin(),ord.end(),[&](int i,int j)
    {
        if(point[i].y!=point[j].y)return point[i].y>point[j].y;
        return point[i].x>point[j].x;
    });
    vector<int>dis(m<<1,INF);
    auto bfs=[&](int start)
    {
        int s=gra[start][0].second;
        deque<int>q;
        q.emplace_back(s);
        dis[s]=0;
        while(!q.empty())
        {
            int u=q.front();
            q.pop_front();
            for(auto& [v,w]:gra2[u])
            {
                if(dis[v]>dis[u]+w)
                {
                    dis[v]=dis[u]+w;
                    if(w==0)q.emplace_front(v);
                    else q.emplace_back(v);
                }
            }
        }   
    };
    for(int i=0;i<n;++i)
    {
        int u=ord[i];
        if(gra[u].empty())continue;
        if(dis[gra[u][0].second]==INF)bfs(u);
    }
    vector<int>ans;
    for(int i=0;i<m;++i)
        if(dis[i<<1]==dis[i<<1|1])
            ans.emplace_back(i+1);
    cout<<ans.size()<<'\n';
    for(int& i:ans)cout<<i<<'\n';
}

```
</details>