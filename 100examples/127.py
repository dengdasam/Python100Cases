# 实例127：二分查找边界
#
# 题目：在含重复元素的有序数组中，找出目标值的「第一个」和「最后一个」位置。
#
# 程序分析：普通二分找到目标就返回，但重复元素时不能确定是哪一个。
#           找左边界：找到后不返回，继续收缩右边界；
#           找右边界：找到后继续收缩左边界。
#           注意用 mid = left + (right - left) // 2 防止两数相加溢出（大数场景）。


def lower_bound(nums, target):
    """返回第一个 >= target 的下标。"""
    left, right = 0, len(nums)          # 注意是 len，不是 len-1
    while left < right:
        mid = left + (right - left) // 2
        if nums[mid] < target:
            left = mid + 1
        else:
            right = mid
    return left


def upper_bound(nums, target):
    """返回第一个 > target 的下标。"""
    left, right = 0, len(nums)
    while left < right:
        mid = left + (right - left) // 2
        if nums[mid] <= target:
            left = mid + 1
        else:
            right = mid
    return left


data = [1, 2, 2, 2, 3, 5, 5, 8]
print('数组:', data)

for t in (2, 5, 4, 1, 8, 9):
    lo = lower_bound(data, t)
    hi = upper_bound(data, t)
    exists = lo < len(data) and data[lo] == t
    print(f'target={t}: 左边界={lo}, 右边界={hi}, 出现次数={hi - lo if exists else 0}, 是否存在={exists}')

# 用这两个原语做常见查询
print('\n小于 5 的个数:', lower_bound(data, 5))
print('小于等于 5 的个数:', upper_bound(data, 5))
print('等于 5 的个数:', upper_bound(data, 5) - lower_bound(data, 5))

# 标准库等价写法
import bisect

print('\nbisect_left(2) =', bisect.bisect_left(data, 2), '| 手写 lower_bound =', lower_bound(data, 2))
print('bisect_right(2) =', bisect.bisect_right(data, 2), '| 手写 upper_bound =', upper_bound(data, 2))

# 实战：查找区间 [a, b] 内所有元素
def count_in_range(nums, a, b):
    return upper_bound(nums, b) - lower_bound(nums, a)


print('\n区间 [2, 5] 内元素个数:', count_in_range(data, 2, 5))

# 实战：旋转数组找最小值（有序数组被旋转后仍可用二分）
def find_min_rotated(nums):
    left, right = 0, len(nums) - 1
    while left < right:
        mid = (left + right) // 2
        if nums[mid] > nums[right]:
            left = mid + 1
        else:
            right = mid
    return nums[left]


for arr in ([3, 4, 5, 1, 2], [4, 5, 6, 7, 0, 1, 2], [11, 13, 15, 17]):
    print('旋转数组', arr, '最小值 =', find_min_rotated(arr))
