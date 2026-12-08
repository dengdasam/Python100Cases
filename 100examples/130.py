# 实例130：插入排序
#
# 题目：实现插入排序，并与前两种对比适用场景。
#
# 程序分析：像整理扑克牌：把当前元素插入到前面已排好序的部分中正确的位置。
#           最好情况（已有序）只要 O(n)，最坏 O(n²)；
#           数据量小或基本有序时，它往往比快排更快，所以很多库的快排实现会在
#           子数组长度很小时切换到插入排序。

import time


def insertion_sort(nums, trace=False):
    a = nums[:]
    for i in range(1, len(a)):
        current = a[i]                # 待插入的元素
        j = i - 1
        # 比 current 大的元素依次后移腾出位置
        while j >= 0 and a[j] > current:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = current            # 插入正确位置
        if trace:
            print(f'  插入 {current} 后: {a}')
    return a


data = [5, 2, 9, 1, 7, 3]
print('原始:', data)
print('排序过程:')
print('结果:', insertion_sort(data, trace=True))

# 1) 最好情况 vs 最坏情况的比较次数
def count_compare(nums):
    a = nums[:]
    n = 0
    for i in range(1, len(a)):
        cur = a[i]
        j = i - 1
        while j >= 0:
            n += 1
            if a[j] > cur:
                a[j + 1] = a[j]
                j -= 1
            else:
                break
        a[j + 1] = cur
    return n, a


ordered = list(range(1, 9))
reversed_data = list(range(9, 1, -1))
print('\n已有序:', ordered, '-> 比较次数', count_compare(ordered)[0], '（每个元素只比较 1 次）')
print('完全逆序:', reversed_data, '-> 比较次数', count_compare(reversed_data)[0], '（n(n-1)/2 = 28）')

# 2) 稳定性：插入排序是稳定的
items = [(3, 'a'), (1, 'b'), (3, 'c'), (1, 'd')]


def insertion_by_key(items):
    a = items[:]
    for i in range(1, len(a)):
        cur = a[i]
        j = i - 1
        while j >= 0 and a[j][0] > cur[0]:    # 严格大于才后移 -> 稳定
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = cur
    return a


print('\n稳定性验证:')
print('  原顺序:', items)
print('  排序后:', insertion_by_key(items), '-> 相等元素顺序保持不变')

# 3) 性能实测：基本有序时插入排序反超
import random

random.seed(0)
n = 3000
nearly_sorted = list(range(n))
for _ in range(n // 50):                      # 只打乱少量元素
    i, j = random.randrange(n), random.randrange(n)
    nearly_sorted[i], nearly_sorted[j] = nearly_sorted[j], nearly_sorted[i]

start = time.perf_counter()
insertion_sort(nearly_sorted)
ins_cost = time.perf_counter() - start

start = time.perf_counter()
sorted(nearly_sorted)
builtin_cost = time.perf_counter() - start

print(f'\n{n} 个基本有序的数据:')
print(f'  插入排序 {ins_cost * 1000:.1f} ms')
print(f'  内置 Timsort {builtin_cost * 1000:.2f} ms（Timsort 专门针对有序数据优化，所以仍更快）')

# 4) 二分插入：减少比较次数（但移动次数不变）
import bisect


def insertion_sort_bisect(nums):
    a = nums[:]
    for i in range(1, len(a)):
        cur = a[i]
        pos = bisect.bisect_right(a, cur, 0, i)   # 二分找插入点
        a.insert(pos, cur)
        del a[i + 1]                              # 删除原来的位置
    return a


print('\n二分插入版本结果一致:', insertion_sort_bisect(data) == sorted(data))
