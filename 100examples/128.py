# 实例128：冒泡排序
#
# 题目：实现冒泡排序，并加入「本轮无交换则提前结束」的优化。
#
# 程序分析：每轮把相邻的两个数比较，大的往后挪，一轮下来最大值就到末尾。
#           时间复杂度 O(n²)，但实现简单、稳定（相等元素不换位）。
#           优化点：若某一轮没有交换，说明已经有序，可以提前退出。

import random


def bubble_sort(nums, trace=False):
    a = nums[:]                          # 不改动原数组
    n = len(a)
    for i in range(n - 1):
        swapped = False
        # 每轮结束后，末尾 i 个元素已经就位，所以内层只到 n-1-i
        for j in range(n - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if trace:
            print(f'  第 {i + 1} 轮: {a}')
        if not swapped:                  # 本轮无交换，提前结束
            if trace:
                print(f'  第 {i + 1} 轮无交换，提前结束')
            break
    return a


data = [5, 2, 9, 1, 7, 3]
print('原始:', data)
print('排序过程:')
result = bubble_sort(data, trace=True)
print('结果:', result)
print('原数组未被修改:', data)

# 已经有序的数组：第一轮就结束，体现优化效果
ordered = [1, 2, 3, 4, 5]
print('\n已有序数组:')
bubble_sort(ordered, trace=True)

# 逆序数组：最坏情况，需要 n-1 轮
reversed_data = [5, 4, 3, 2, 1]
print('\n完全逆序的数组（最坏情况）:')
bubble_sort(reversed_data, trace=True)

# 稳定性验证：相同值的相对顺序不变
pairs = [(3, 'a'), (1, 'b'), (3, 'c'), (1, 'd')]
sorted_pairs = bubble_sort(pairs, key=None) if False else None
# 用元组默认比较会按 (值, 标签) 排，这里手工按第一个元素排来验证稳定性
def stable_bubble(items):
    a = items[:]
    for i in range(len(a) - 1):
        swapped = False
        for j in range(len(a) - 1 - i):
            if a[j][0] > a[j + 1][0]:     # 只比较第一个元素（严格大于才交换 -> 稳定）
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:
            break
    return a


print('\n稳定性验证:')
print('  原顺序:', pairs)
print('  排序后:', stable_bubble(pairs), '-> 两个 3 和两个 1 的内部顺序保持不变')

# 用随机数据对比 Python 内置排序
random.seed(42)
rand_data = [random.randint(1, 100) for _ in range(10)]
print('\n随机数据:', rand_data)
print('冒泡结果:', bubble_sort(rand_data))
print('内置结果:', sorted(rand_data))
print('两者一致:', bubble_sort(rand_data) == sorted(rand_data))
