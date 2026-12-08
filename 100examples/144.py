# 题目：0-1 背包问题
# 有 n 件物品，每件有重量 w 和价值 v，背包容量为 C，每件最多取一次，
# 求能装下的最大价值。
#
# dp[i][c] = 只考虑前 i 件物品、容量为 c 时的最大价值
# 转移：dp[i][c] = max(不取第 i 件: dp[i-1][c],
#                     取第 i 件: dp[i-1][c-w[i]] + v[i])
#
# 一维写法必须「容量倒序遍历」，否则同一件物品会被重复取，退化成完全背包。


def knapsack_2d(weights, values, cap):
    n = len(weights)
    # dp[i][c] 前 i 件、容量 c
    dp = [[0] * (cap + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        w, v = weights[i - 1], values[i - 1]
        for c in range(cap + 1):
            dp[i][c] = dp[i - 1][c]                     # 不取
            if c >= w:
                dp[i][c] = max(dp[i][c], dp[i - 1][c - w] + v)   # 取
    return dp[n][cap], dp


def knapsack_1d(weights, values, cap):
    dp = [0] * (cap + 1)
    for w, v in zip(weights, values):
        for c in range(cap, w - 1, -1):     # 倒序！保证每件只用一次
            dp[c] = max(dp[c], dp[c - w] + v)
    return dp[cap], dp


def knapsack_picks(weights, values, cap):
    """回溯 dp 表，还原究竟装了哪几件。"""
    best, dp = knapsack_2d(weights, values, cap)
    picks = []
    c = cap
    for i in range(len(weights), 0, -1):
        if dp[i][c] != dp[i - 1][c]:        # 说明取了第 i 件
            picks.append(i - 1)
            c -= weights[i - 1]
    return best, picks[::-1]


def knapsack_unbounded(weights, values, cap):
    """完全背包：每件可以取无限次。一维写法改成容量正序遍历即可。"""
    dp = [0] * (cap + 1)
    for c in range(1, cap + 1):
        for w, v in zip(weights, values):
            if c >= w:
                dp[c] = max(dp[c], dp[c - w] + v)
    return dp[cap]


def knapsack_count(weights, cap):
    """计数类 DP：有多少种方式刚好装满容量（每件最多一次）。"""
    dp = [0] * (cap + 1)
    dp[0] = 1
    for w in weights:
        for c in range(cap, w - 1, -1):
            dp[c] += dp[c - w]
    return dp[cap]


if __name__ == '__main__':
    names = ['水', '书', '食物', '外套', '相机']
    weights = [3, 2, 4, 5, 1]
    values = [10, 3, 12, 15, 2]
    cap = 10

    print('物品:')
    for nm, w, v in zip(names, weights, values):
        print(f'  {nm:<4} 重 {w}  值 {v}  性价比 {v / w:.2f}')
    print(f'背包容量: {cap}')
    print()

    best2, dp = knapsack_2d(weights, values, cap)
    best1, _ = knapsack_1d(weights, values, cap)
    print('二维 DP 最优值:', best2)
    print('一维 DP 最优值:', best1)
    print('两种写法一致  :', best2 == best1)
    print()
    print('dp 表（行=前 i 件，列=容量 0~10）:')
    print('     ' + ''.join(f'{c:>4}' for c in range(cap + 1)))
    for i, row in enumerate(dp):
        label = '空' if i == 0 else names[i - 1]
        print(f'{label:<5}' + ''.join(f'{x:>4}' for x in row))
    print()

    val, picks = knapsack_picks(weights, values, cap)
    print('选择的物品:', [names[i] for i in picks])
    print('总重:', sum(weights[i] for i in picks), ' 总值:', val)
    print()

    # 正序遍历会变成完全背包，用来证明「倒序」是必须的
    wrong = [0] * (cap + 1)
    for w, v in zip(weights, values):
        for c in range(w, cap + 1):         # 故意正序
            wrong[c] = max(wrong[c], wrong[c - w] + v)
    print('若误用正序遍历（实际变成了完全背包，允许重复取）:', wrong[cap])
    print('完全背包正确解                                  :', knapsack_unbounded(weights, values, cap))
    print(f'两者同为 {wrong[cap]} 只是巧合：0-1 的上界是 {best2}，重复取能拿到更多')
    print()

    print('刚好装满容量 10 的方案数:', knapsack_count(weights, cap))
    print('刚好装满容量 1 的方案数 :', knapsack_count(weights, 1))
    print('刚好装满容量 0 的方案数 :', knapsack_count(weights, 0))
