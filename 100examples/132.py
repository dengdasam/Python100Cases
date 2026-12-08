# 实例132：快速排序
#
# 题目：实现快速排序，并对比「单路划分」与「三路划分」在大量重复元素下的表现。
#
# 程序分析：选一个枢轴（pivot），把小于它的放左边、大于它的放右边，再递归处理两边。
#           平均 O(n log n)，但有序数组 + 取首元素作枢轴会退化到 O(n²)。
#           三路快排把「等于枢轴」的元素集中到中间，遇到大量重复值时明显更快。

import random
import time
import sys

sys.setrecursionlimit(10000)


# 1) 单路快排：取最后一个元素作枢轴，用 Lomuto 划分
def quick_sort(nums):
    if len(nums) <= 1:
        return nums[:]
    pivot = nums[-1]
    less, greater = [], []
    for x in nums[:-1]:
        if x <= pivot:
            less.append(x)
        else:
            greater.append(x)
    return quick_sort(less) + [pivot] + quick_sort(greater)


data = [38, 27, 43, 3, 9, 82, 10]
print('原始:', data)
print('结果:', quick_sort(data))

# 2) 就地快排：不创建新列表，节省内存
def quick_sort_inplace(nums, low=0, high=None):
    if high is None:
        high = len(nums) - 1
    if low < high:
        p = partition(nums, low, high)
        quick_sort_inplace(nums, low, p - 1)
        quick_sort_inplace(nums, p + 1, high)
    return nums


def partition(nums, low, high):
    pivot = nums[high]
    i = low - 1
    for j in range(low, high):
        if nums[j] <= pivot:
            i += 1
            nums[i], nums[j] = nums[j], nums[i]
    nums[i + 1], nums[high] = nums[high], nums[i + 1]
    return i + 1


arr = [38, 27, 43, 3, 9, 82, 10]
quick_sort_inplace(arr)
print('就地版:', arr)

# 3) 三路快排：处理大量重复元素的最优解
def quick_sort_3way(nums):
    if len(nums) <= 1:
        return nums[:]
    pivot = nums[0]
    less, equal, greater = [], [], []
    for x in nums:
        if x < pivot:
            less.append(x)
        elif x == pivot:
            equal.append(x)
        else:
            greater.append(x)
    return quick_sort_3way(less) + equal + quick_sort_3way(greater)


print('三路快排:', quick_sort_3way(data))

# 4) 性能对比：大量重复元素时，三路划分优势明显
random.seed(1)
dup_data = [random.randint(1, 5) for _ in range(2000)]      # 只有 5 种值

start = time.perf_counter()
quick_sort(dup_data)
t1 = time.perf_counter() - start

start = time.perf_counter()
quick_sort_3way(dup_data)
t3 = time.perf_counter() - start

print(f'\n2000 个随机值（取值范围仅 1~5，大量重复）:')
print(f'  单路快排  {t1 * 1000:6.1f} ms')
print(f'  三路快排  {t3 * 1000:6.1f} ms')
print(f'  三路快排快约 {t1 / t3:.1f} 倍（重复值越多，差距越大）')

# 5) 已排序数组的退化问题：取首/尾作枢轴会栈溢出，随机取枢轴可缓解
def quick_sort_random(nums):
    if len(nums) <= 1:
        return nums[:]
    pivot = random.choice(nums)                # 随机选枢轴，避开最坏情况
    less = [x for x in nums if x < pivot]
    equal = [x for x in nums if x == pivot]
    greater = [x for x in nums if x > pivot]
    return quick_sort_random(less) + equal + quick_sort_random(greater)


ordered = list(range(1000))
print('\n1000 个已有序数据的随机枢轴版本:', quick_sort_random(ordered) == ordered)

# 6) 验证排序正确性（与标准库对比）
random.seed(2)
for _ in range(3):
    sample = [random.randint(0, 100) for _ in range(50)]
    assert quick_sort_3way(sample) == sorted(sample)
print('随机数据多次校验通过')
