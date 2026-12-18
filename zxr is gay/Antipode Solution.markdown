对于一种选择方案, 记 $L_u = \min(u_i)$, $R_u = \max(u_i). $

容易得到, 题目的任务是最小化

$$ 4(R_x + R_y + R_z - L_x - L_y - L_z) $$
 
## 将所有方案统一

设 $M_u$ 为 $ \max(|u_i|) $. 会发现, 对于任意一种选择方案, 必然有 $L_u = -M_u$ 或 $R_u = M_u. $ 所以, 当 $R_u \neq M_u$ 时, 一定有 $L_u = -M_u$. 因此, 只需要将所有点的 $u$ 坐标值取相反数, 就可以得到 $R_u = M_u. $

取相反数的方法一共有 $2^3 = 8$ 种. 但是事实上, 完全相反的取法得到的答案是一致的. 所以只需要 $4$ 种取法: 

$x$ 坐标不变, $y$ 坐标不变, $z$ 坐标不变. \
$x$ 坐标不变, $y$ 坐标取反, $z$ 坐标不变. \
$x$ 坐标不变, $y$ 坐标不变, $z$ 坐标取反. \
$x$ 坐标不变, $y$ 坐标取反, $z$ 坐标取反. 

然后假设在每一种取法中, $R_x, R_y, R_z$ 都固定了. 然后找出最小的

$$ 4(M_x + M_y + M_z - L_x - L_y - L_z). $$

因此, 现在的任务简化成: 最大化 $L_x + L_y + L_z$. 

## 观察

考虑一组 $L_x, L_y, L_z$ 是否可行. 会发现, 当发生冲突的时候, 这个冲突都可以被其中两维单独检测出来.

冲突的发生, 其实源自于在两点中强制选择某个点的冲突. 比如说, 对于一个点, 它的 $u$ 坐标 $u_i$, 满足 $u_i \ge L_u, -u_i < L_u$, 此时就只能选择这对点中的一个. 当不同的维度要满足它同时要选择这对点中的两个, 就会发生冲突. 因为有两个点, 对应的就是两维. 

也就是说, 只要保证两两之间满足条件, 就等价于同时满足三维的条件. 

这启示着: 可以定义 $f_{uv}(x)$ 表示: 当要求 $L_u = x$ 时, 可达的最大的 $L_v$. 

## 计算 $f$

观察中指出: 固定了两维 $u, v$ 后, 剩下那一维不影响. 
所以对于一个点, 只需观察它的 $u_i, v_i$. 

固定一个 $x$, 然后进行分类讨论: 

当 $\min(u_i, -u_i) \ge x$ 无论怎么取都能满足条件, 所以对答案的贡献为 $|v_i|$. 

当 $\max(u_i, -u_i) \le x$ 无论怎么取都不能满足条件, 所以对答案的贡献为 $ -\infty $. 

否则, 如果 $u_i \ge x$, 对答案的贡献是 $ v_i. $ \
如果 $ -u_i \ge x$, 对答案的贡献是 $ -v_i. $

但是还有个问题: $x$ 值域很大. 但是只有 $O(n)$ 个关键点, 其实就是 $ \{ u_1, -u_1, u_2, \cdots \} $. 只需要关注这些值就够了. 

直接这么做, 时间复杂度是 $O(n^2)$ 的. 代码实现时, 可以这么做: 

``` cpp 
void calc_f(int u, int v)
{
    int mxv = INF;

    for(int i = 0; i <= n * 2 + 3; ++i)
    {
        updateEvent[i] = INF;
    }

    for(int i = 1; i <= n; ++i)
    {
        mxv = min(mxv, abs(pos[i][v]));
        if(pos[i][u] <= 0 && pos[i][v] >= 0) // 意味着最大值由较小侧取到, 经过较小侧之后应当改变贡献.
        {
            int keypos = query_val(u, pos[i][u]);
            updateEvent[keypos + 1] = min(-pos[i][v], updateEvent[keypos + 1]);
        }
        if(pos[i][u] >= 0 && pos[i][v] <= 0) // 一样
        {
            int keypos = query_val(u, -pos[i][u]);
            updateEvent[keypos + 1] = min(pos[i][v], updateEvent[keypos + 1]);
        }
        int keypos = query_val(u, abs(pos[i][u]));
        updateEvent[keypos + 1] = -INF;
    }

    for(int pos_u = 0; pos_u < (int)lsh[u].size(); ++pos_u)
    {
        mxv = min(mxv, updateEvent[pos_u]);
        f[pos_u][u][v] = mxv;
    }
}
```

## 计算答案

考虑固定一个 $x$. 然后可得 $y, z$ 坐标有这样的限制: 
$$ y \le f_{xy}(x). $$
$$ z \le f_{xz}(x). $$

对于 $y, z$ 之间, 还有一个限制: 
$$ z \le f_{yz}(y). $$

如果固定了 $x, y$, 则 $z$ 的最大取值就是 
$ \min(f_{xz}(x), f_{yz}(y)). $
从而要求的答案就是 

$$ x + \max_{y \le f_{xy}(x)}(y + min(f_{xz}(x), f_{yz}(y))). $$

直接求时间复杂度仍然不可接受. 由于这里的优化比较复杂, 会展开讲解. 

## 优化

假设 $y$ 这一维上的关键点按位置排序后是 $ Y_1, Y_2, \cdots $

考虑从大到小枚举 $x$. 

首先有一个性质: $f_{uv}(x)$ 随着 $x$ 的增加, 是单调不增的. 反过来, 随着 $x$ 的减小, 是单调不减的. 

现在来考虑维护指针 $ptr_1$, 表示最大的, 可以满足 $Y_{ptr_1} \le f_{xy}(x)$ 的位置. 

还有一个关键的部分是 $ f_{xz}(x) $ 和 $ f_{yz}(y) $ 之间的大小关系. 考虑再维护指针 $ptr_2$, 表示最小的满足 $ f_{yz}(Y_{ptr_2}) \le f_{xz}(x) $ 的位置. 

注意, $ptr_1$ 会不断增大; 而 $ptr_2$ 会不断减小. 而大于等于 $ptr_2$ 的位置, 最小值取自于 $f_{yz}(y)$. 小于 $ptr_2$ 的位置, 最小值取自于 $f_{xz}(x)$. 而且, 只有小于等于 $ptr_1$ 的位置可以对最大值做贡献. 

对于 $ ptr_2 \le i \le ptr_1 $: 只要形成了这个区间, 我们只需要求出其中最大的 $ f_{yz}(y) + Y_i $. 由于前面说明了, 这个区间只会越来越大, 所以之前的最大值不会消失, 拓展到一个位置更新一下就可以了. 

对于 $i \le \min(ptr_2 - 1, ptr_1)$: 观察 $ Y_i + f_{xz}(x) $, 后面是定值, 因此只需取最大的那个即可. 

代码可以这么写: 

``` cpp
int Maximize_L()
{
    calc_f(0, 1);
    calc_f(0, 2);
    calc_f(1, 2);

    int best = -INF;

    int mxy_ptr = -1; // 最大 s.t. y <= f_01(x)
    int mny_ptr = lsh[1].size(); // 最小 s.t. f_12(y) <= f_02(x)

    int mx = -INF;

    for(int x = (int)lsh[0].size() - 1; x >= 0; --x)
    {
        int real_x = lsh[0][x];
        int Limit_Y = f[x][0][1];
        if(Limit_Y < -INF / 2) continue;

        while(mxy_ptr + 1 < lsh[1].size() && lsh[1][mxy_ptr + 1] <= Limit_Y)
        {
            ++mxy_ptr;
            if(mny_ptr <= mxy_ptr)
            {
                mx = max(mx, lsh[1][mxy_ptr] + f[mxy_ptr][1][2]);
            }
        }

        int Limit_Z = f[x][0][2];
        if(Limit_Z < -INF / 2) continue;

        while(mny_ptr > 0 && f[mny_ptr - 1][1][2] <= Limit_Z)
        {
            --mny_ptr;
            if(mny_ptr <= mxy_ptr)
            {
                mx = max(mx, lsh[1][mny_ptr] + f[mny_ptr][1][2]);
            }
        }
        
        int cur = mx;
        
        int idx = min(mny_ptr - 1, mxy_ptr);
        if(idx >= 0)
        {
            cur = max(cur, lsh[1][idx] + Limit_Z);
        }

        best = max(best, cur + lsh[0][x]);
    }

    return best;
}
```