# 题目：动态规划入门
# 三道题分别是「爬楼梯」「打家劫舍」「最长递增子序列」，
# 覆盖了 DP 最常见的三种状态定义方式。
#
# DP 四步法：
#   1. 定状态：dp[i] 到底表示什么
#   2. 写转移：dp[i] 从哪些更小的状态过来
#   3. 划边界：最小规模直接给答案
#   4. 算顺序：保证依赖的状态先算出来

from functools import lru_cache


# ---------- 1. 爬楼梯 / 斐波那契 ----------

def climb_stairs(n):
    """每次走 1 或 2 阶，问走完 n 阶有多少种走法。
    dp[i] = dp[i-1] + dp[i-2]，因为最后一步要么从 i-1 迈 1 阶，要么从 i-2 迈 2 阶。"""
    if n <= 2:
        return n
    # 滚动变量：只留前两个状态，空间 O(1)
    a, b = 1, 2
    for _ in range(3, n + 1):
        a, b = b, a + b
    return b


def climb_stairs_table(n):
    """保留整张表，方便打印观察。"""
    if n <= 0:
        return 0, []
    dp = [0] * (n + 1)
    dp[0] = 1                     # 定义「不走」为 1 种，转移才能统一
    dp[1] = 1
    for i in range(2, n + 1):
        dp[i] = dp[i - 1] + dp[i - 2]
    return dp[n], dp


# ---------- 2. 打家劫舍 ----------

def rob(nums):
    """不能偷相邻两家，求最大金额。
    dp[i] = max(dp[i-1], dp[i-2] + nums[i])
    即「不偷第 i 家」或「偷第 i 家 + 前 i-2 家的最优」。"""
    prev2 = 0        # dp[i-2]
    prev1 = 0        # dp[i-1]
    for x in nums:
        prev1, prev2 = max(prev1, prev2 + x), prev1
    return prev1


def rob_plan(nums):
    """返回最大金额与实际选择的下标，用回溯 dp 表的方式。"""
    n = len(nums)
    if n == 0:
        return 0, []
    dp = [0] * (n + 1)
    dp[1] = nums[0]
    for i in range(2, n + 1):
        dp[i] = max(dp[i - 1], dp[i - 2] + nums[i - 1])
    picks = []
    i = n
    while i > 0:
        if dp[i] != dp[i - 1]:        # 说明第 i 家被偷了
            picks.append(i - 1)
            i -= 2
        else:
            i -= 1
    return dp[n], picks[::-1]


def rob_circular(nums):
    """环形房屋：首尾相邻，分「不含首」和「不含尾」两种情况取最大。"""
    if not nums:
        return 0
    if len(nums) == 1:
        return nums[0]
    return max(rob(nums[:-1]), rob(nums[1:]))


# ---------- 3. 最长递增子序列 ----------

def lis_dp(nums):
    """dp[i] = 以 nums[i] 结尾的最长递增子序列长度，O(n^2)。"""
    if not nums:
        return 0
    n = len(nums)
    dp = [1] * n
    for i in range(1, n):
        for j in range(i):
            if nums[j] < nums[i]:
                dp[i] = max(dp[i], dp[j] + 1)
    return max(dp), dp


def lis_reconstruct(nums):
    """在 O(n^2) 版本上加 parent 数组，还原出一条具体子序列。"""
    n = len(nums)
    if n == 0:
        return []
    dp = [1] * n
    parent = [-1] * n
    best_end = 0
    for i in range(1, n):
        for j in range(i):
            if nums[j] < nums[i] and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
                parent[i] = j
        if dp[i] > dp[best_end]:
            best_end = i
    seq = []
    i = best_end
    while i != -1:
        seq.append(nums[i])
        i = parent[i]
    return seq[::-1]


def lis_binary(nums):
    """贪心 + 二分，O(n log n)。tails[k] = 长度为 k+1 的递增子序列的最小结尾值。"""
    import bisect
    tails = []
    for x in nums:
        i = bisect.bisect_left(tails, x)
        if i == len(tails):
            tails.append(x)       # x 比所有结尾都大，长度 +1
        else:
            tails[i] = x          # 用更小的结尾替换，给后面留更多余地
    return len(tails)


if __name__ == '__main__':
    print('=== 爬楼梯 ===')
    for n in (1, 2, 3, 5, 10):
        print(f'  {n} 阶: {climb_stairs(n)} 种')
    total, table = climb_stairs_table(10)
    print('  dp 表:', table)
    print('  滚动版本与打表一致:', all(climb_stairs(n) == climb_stairs_table(n)[0]
                                   for n in range(1, 30)))
    print()

    print('=== 打家劫舍 ===')
    for case in ([1, 2, 3, 1], [2, 7, 9, 3, 1], [5, 5, 10, 100, 10, 5]):
        amount, picks = rob_plan(case)
        got = [case[i] for i in picks]
        print(f'  {case} -> 最大 {amount}，偷下标 {picks} 即 {got}，合计 {sum(got)}')
    print()

    print('  环形房屋 [2,3,2]      ->', rob_circular([2, 3, 2]), '(首尾不能同偷)')
    print('  环形房屋 [1,2,3,1]    ->', rob_circular([1, 2, 3, 1]))
    print('  普通房屋 [2,3,2]      ->', rob([2, 3, 2]))
    print()

    print('=== 最长递增子序列 ===')
    for case in ([10, 9, 2, 5, 3, 7, 101, 18], [0, 1, 0, 3, 2, 3], [7, 7, 7, 7]):
        length, dp = lis_dp(case)
        print(f'  {case}')
        print(f'    dp 表 = {dp}，最长长度 = {length}')
        print(f'    一组解 = {lis_reconstruct(case)}')
        print(f'    二分法 = {lis_binary(case)}，两法一致: {length == lis_binary(case)}')
    print()

    # 性能对比：n=300 时 O(n^2) 与 O(n log n) 的差距
    import random
    random.seed(42)
    big = [random.randint(1, 10000) for _ in range(300)]
    print('n=300 随机序列:')
    print('  O(n^2) 结果:', lis_dp(big)[0], ' O(n log n) 结果:', lis_binary(big))
