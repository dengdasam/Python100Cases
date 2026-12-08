# 实例126：二分查找
#
# 题目：在有序数组中查找目标值，返回其下标；不存在则返回 -1。并对比标准库 bisect。
#
# 程序分析：二分查找每次把搜索范围减半，时间复杂度 O(log n)，但要求数据有序。
#           关键是「循环条件」与「区间开闭」要一致，否则容易出现死循环或漏查。

# 1) 手写版：闭区间 [left, right]
def binary_search(nums, target):
    left, right = 0, len(nums) - 1
    while left <= right:                     # 闭区间，所以是 <=
        mid = (left + right) // 2
        if nums[mid] == target:
            return mid
        elif nums[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1


data = [1, 3, 5, 7, 9, 11, 13, 15]
print(data)
for t in (7, 1, 15, 8):
    print(f'查找 {t} -> 下标 {binary_search(data, t)}')


# 2) 递归版：逻辑更贴近定义，但递归深度是 O(log n)
def binary_search_rec(nums, target, left=0, right=None):
    if right is None:
        right = len(nums) - 1
    if left > right:
        return -1
    mid = (left + right) // 2
    if nums[mid] == target:
        return mid
    if nums[mid] < target:
        return binary_search_rec(nums, target, mid + 1, right)
    return binary_search_rec(nums, target, left, mid - 1)


print('递归版查 11 ->', binary_search_rec(data, 11))

# 3) 标准库 bisect：bisect_left 返回「插入位置」
import bisect

print('bisect_left(7)  =', bisect.bisect_left(data, 7))
print('bisect_left(8)  =', bisect.bisect_left(data, 8), '(8 不存在，返回应插入的位置)')
print('bisect_right(7) =', bisect.bisect_right(data, 7))

# 用 bisect 实现查找
def search_by_bisect(nums, target):
    i = bisect.bisect_left(nums, target)
    return i if i < len(nums) and nums[i] == target else -1


print('bisect 实现查 13 ->', search_by_bisect(data, 13))

# 4) 用二分查找求平方根（在答案空间上二分，不依赖数组）
def my_sqrt(n, precision=1e-10):
    lo, hi = 0.0, max(1.0, n)
    while hi - lo > precision:
        mid = (lo + hi) / 2
        if mid * mid < n:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


print('sqrt(2) ≈', round(my_sqrt(2), 6))

# 5) 复杂度对比：线性查找 vs 二分查找的探测次数
def linear_search(nums, target):
    for i, v in enumerate(nums):
        if v == target:
            return i
    return -1


big = list(range(0, 1000000, 2))
print('线性查找在 50 万数据中找 999998:', linear_search(big, 999998), '(最坏需 50 万次比较)')
print('二分查找同样目标:', binary_search(big, 999998), '(约 19 次比较)')
