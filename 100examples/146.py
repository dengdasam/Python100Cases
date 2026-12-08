# 题目：回溯法——全排列与组合
# 回溯 = 深度优先搜索 + 撤销选择。骨架永远是三段：
#   做出选择 -> 递归下一层 -> 撤销选择
# 「撤销」这一步是回溯的灵魂，漏了它就是什么都没改。

import itertools


def permutations(nums):
    """无重复元素的全排列，总数为 n!。"""
    res = []
    used = [False] * len(nums)
    path = []

    def back():
        if len(path) == len(nums):
            res.append(path[:])          # 必须拷贝，path 后面还会被改
            return
        for i in range(len(nums)):
            if used[i]:
                continue
            used[i] = True
            path.append(nums[i])
            back()
            path.pop()                   # 撤销
            used[i] = False              # 撤销

    back()
    return res


def permutations_unique(nums):
    """含重复元素：先排序，再「同层相同值只取第一个」，否则会出重复答案。"""
    nums = sorted(nums)
    res = []
    used = [False] * len(nums)
    path = []

    def back():
        if len(path) == len(nums):
            res.append(path[:])
            return
        for i in range(len(nums)):
            if used[i]:
                continue
            # 关键剪枝：前一个相同值刚被撤销，再取当前值就是重复
            if i > 0 and nums[i] == nums[i - 1] and not used[i - 1]:
                continue
            used[i] = True
            path.append(nums[i])
            back()
            path.pop()
            used[i] = False

    back()
    return res


def combinations(nums, k):
    """从 nums 里取 k 个，不关心顺序。用 start 保证只往后取，避免重复。"""
    res = []
    path = []

    def back(start):
        if len(path) == k:
            res.append(path[:])
            return
        # 剪枝：剩下的元素不够凑满 k 个就直接返回
        need = k - len(path)
        for i in range(start, len(nums) - need + 1):
            path.append(nums[i])
            back(i + 1)
            path.pop()

    back(0)
    return res


def subsets(nums):
    """所有子集：每个元素「选或不选」，共 2^n 个。"""
    res = []
    path = []

    def back(i):
        if i == len(nums):
            res.append(path[:])
            return
        back(i + 1)                      # 不选第 i 个
        path.append(nums[i])             # 选第 i 个
        back(i + 1)
        path.pop()

    back(0)               # 别漏了启动递归
    return res


def combination_sum(nums, target):
    """无重复元素、可重复取，和为 target 的所有组合。"""
    nums = sorted(nums)
    res = []
    path = []

    def back(start, remain):
        if remain == 0:
            res.append(path[:])
            return
        for i in range(start, len(nums)):
            if nums[i] > remain:         # 排序后，后面只会更大，剪枝
                break
            path.append(nums[i])
            back(i, remain - nums[i])    # 注意传 i 而不是 i+1，允许重复取
            path.pop()

    back(0, target)
    return res


if __name__ == '__main__':
    print('=== 全排列 ===')
    res = permutations([1, 2, 3])
    print('  [1,2,3] 的排列:', res)
    print('  数量:', len(res), ' 应为 3! = 6')
    print('  与 itertools 一致:', res == [list(t) for t in itertools.permutations([1, 2, 3])])
    print()

    print('=== 去重排列 ===')
    res_u = permutations_unique([1, 1, 2])
    print('  [1,1,2] 的排列:', res_u)
    print('  数量:', len(res_u), ' 应为 3!/2! = 3')
    print('  不做去重的结果:', permutations([1, 1, 2]), '(6 个，有 3 个重复)')
    print()

    print('=== 组合 ===')
    for k in (1, 2, 3):
        c = combinations([1, 2, 3, 4], k)
        print(f'  从 [1,2,3,4] 取 {k} 个:', c, ' 共', len(c), '种')
    print()

    print('=== 子集 ===')
    subs = subsets([1, 2, 3])
    print('  [1,2,3] 的子集:', subs)
    print('  数量:', len(subs), ' 应为 2^3 = 8')
    print()

    print('=== 组合总和 ===')
    print('  [2,3,6,7] 凑 7:', combination_sum([2, 3, 6, 7], 7))
    print('  [2,3,5]   凑 8:', combination_sum([2, 3, 5], 8))
    print('  [2]       凑 1:', combination_sum([2], 1), '(无解)')
