# 实例129：选择排序
#
# 题目：实现选择排序，并统计交换次数，与冒泡排序对比。
#
# 程序分析：每轮从未排序部分选出最小值，与该部分首位交换。
#           无论数据如何，比较次数固定为 n(n-1)/2，但交换次数最多 n-1 次，
#           所以「交换成本高」的场景（如大对象）比冒泡有优势。
#           选择排序是不稳定的（远距离交换会打乱相同元素的相对顺序）。


def selection_sort(nums, trace=False):
    a = nums[:]
    n = len(a)
    swap_count = 0
    compare_count = 0

    for i in range(n - 1):
        min_idx = i
        for j in range(i + 1, n):
            compare_count += 1
            if a[j] < a[min_idx]:
                min_idx = j
        if min_idx != i:                  # 只在需要时才交换
            a[i], a[min_idx] = a[min_idx], a[i]
            swap_count += 1
        if trace:
            print(f'  第 {i + 1} 轮: {a}  (最小值下标 {min_idx})')

    return a, compare_count, swap_count


data = [64, 25, 12, 22, 11]
print('原始:', data)
print('排序过程:')
result, cmp_n, swap_n = selection_sort(data, trace=True)
print('结果:', result)
print(f'比较次数: {cmp_n}，交换次数: {swap_n}')

# 与冒泡排序的交换次数对比
def bubble_sort_count(nums):
    a = nums[:]
    swaps = 0
    for i in range(len(a) - 1):
        for j in range(len(a) - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swaps += 1
    return a, swaps


_, bubble_swaps = bubble_sort_count(data)
print(f'同样数据冒泡排序的交换次数: {bubble_swaps}')

# 理论比较次数：n(n-1)/2
n = len(data)
print(f'理论比较次数 n(n-1)/2 = {n * (n - 1) // 2}，实际 {cmp_n}')

# 逆序数据：选择排序交换次数反而更少
rev = [5, 4, 3, 2, 1]
_, c1, s1 = selection_sort(rev)
_, s2 = bubble_sort_count(rev)
print(f'\n逆序数据 {rev}:')
print(f'  选择排序交换 {s1} 次，冒泡排序交换 {s2} 次')

# 稳定性验证：选择排序不稳定
# 关键：只按「第一个元素」比较（模拟只对分数排序、保留原始序号）。
#       若直接比较整个元组，就会借助标签排序，看不出稳定性问题。
def selection_by_key(items):
    a = items[:]
    for i in range(len(a) - 1):
        min_idx = i
        for j in range(i + 1, len(a)):
            if a[j][0] < a[min_idx][0]:       # 只比较 key
                min_idx = j
        if min_idx != i:
            a[i], a[min_idx] = a[min_idx], a[i]
    return a


items = [(2, 'a'), (2, 'b'), (1, 'c')]
sorted_items = selection_by_key(items)
print('\n稳定性验证:')
print('  原顺序:', items)
print('  排序后:', sorted_items)
print('  两个 key=2 的元素原本是 a 在前、b 在后，排序后变成了 b 在前 -> 不稳定')


# 修法：把「交换」改成「逐个后移插入」，即可变稳定
def stable_selection(items):
    a = items[:]
    for i in range(len(a) - 1):
        min_idx = i
        for j in range(i + 1, len(a)):
            if a[j][0] < a[min_idx][0]:
                min_idx = j
        if min_idx != i:
            a.insert(i, a.pop(min_idx))       # 后移而非交换，相等元素相对顺序不变
    return a


print('  稳定的写法（用插入代替交换）:', stable_selection(items))
