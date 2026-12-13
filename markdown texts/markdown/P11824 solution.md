## 题意

给定一棵树，对于所有点 $u$ 询问所有包含 $u$ 的独立集中的最大值之和。答案对 $998244353$ 取模。

数据范围：$n\leq 3\times10^5$。

## 题解

先考虑单次询问怎么求，因为点权 $v_i\in[1,n]$，由容斥原理得 $\max(S)=n-\displaystyle\sum_{i=1}^{n-1}[\max(S)\leq i]$，并设最大值小于等于 $i$ 的包含 $u$ 的独立集方案数为 $T_i(u)$，所以原式可化为 
$$
\begin{aligned}
\sum \max(S)&=\sum\left(n-\sum_{i=1}^{n-1}[\max(S)\leq i]\right)\\
&=nT_n(u)-\sum_{i=1}^{n-1}T_i(u)
\end{aligned}
$$

现在即转化为快速求所有 $T_i(u)$。

考虑扫描线求出动态封禁权值大于 $i$ 的点，初始无点被封禁，方案数即为 $T_n(u)$。考虑把阈值从 $i+1$ 降至 $i$，封禁全部权值为 $i+1$ 的点，此时计算出的答案就是 $T_i(u)$，把它乘上 $-1$ 加进答案即可。

封禁点即把该点基簇中"被选"状态的方案数清零（点仍在树上，只是不能再被选）。这是一个带修的树形计数问题，可用静态 Top Tree 维护。因为 
$$

ans_u=簇内答案\times 簇外答案

$$
所以除了维护簇内的贡献 $dp$ 还要维护一个把全局计数分配回每个点的标记 $tag$。

### 状态定义

定义 $dp(c,\alpha,\beta)$ 为簇 $c$ 的上节点状态为 $\alpha$，下节点状态为 $\beta$（状态指选/不选）簇内的方案数， $tag(c,\alpha,\beta)$ 为簇 $c$ 的上节点状态为 $\alpha$，下节点状态为 $\beta$ **簇外**的累积的方案数的总和。

### 转移
 - `compress`：设 $c$ 由簇 $l,r$ 合并而成，分界点状态为 $k$，则有
 
$$
dp(c,\alpha,\beta)\gets\sum_kdp(l,\alpha,k)\times dp(r,k,\beta)

$$
 - `rake`：设 $c$ 由 $r$ 和并到主干 $l$ 上形成，$r$ 的下界点状态为 $k$，则有
 
$$
dp(c,\alpha,\beta)\gets dp(l,\alpha,\beta)\times\sum_kdp(r,\alpha,k)
$$

### 标记下传

 - `compress`：设 $c$ 的左右儿子为 $l,r$，分界点状态为 $k$，则有

$$
tag(l,\alpha,k)\gets tag(l,\alpha,k)+\sum_\beta tag(c,\alpha,\beta)\times dp(r,k,\beta)\\
tag(r,k, \beta)\gets tag(r,k, \beta)+\sum_\alpha tag(c,\alpha,\beta)\times dp(l,\alpha,k)\\
$$

 - `rake`：设 $c$ 由 $r$ 和并到主干 $l$ 上形成，$r$ 的下界点的状态为 $k$，则有

$$
tag(l,\alpha,\beta)\gets tag(l,\alpha,\beta)+tag(c,\alpha,\beta)\times\sum_kdp(r,\alpha,k)\\
tag(r,\alpha,k)\gets tag(r,\alpha,k)+\sum_{\beta}tag(c,\alpha,\beta)\times dp(l,\alpha,\beta)
$$

### 封禁

在封禁一个点时，先从顶至底 `pushdown` $u$ 至 Top Tree 根上的所有 $tag$，再清零 $dp(u,\cdot,1)$，最后全部 `pushup` 上去即可。
### 统计答案
当 $tag$ 更新至叶子节点时立即把 $u$ 的贡献加上 $dp(u,0,1)\times tag(u,0,1)$。末尾把所有节点的标记全部从顶至底 `pushdown` 下去即可，复杂度 $\mathcal O(n)$。
### 其他细节
虚拟根不能选，初始给根簇 $tag(\cdot,0,\cdot)+n$，每封禁一批点就让 $tag(\cdot,0,\cdot)-1$；

复杂度：因为树高为 $\mathcal O(\log n)$，其他操作均为 $\mathcal O(1)$，故时间 $\mathcal O(n\log n)$，空间 $\mathcal O(n)$。