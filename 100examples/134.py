# 实例134：计数排序
#
# 题目：实现计数排序，理解它的适用边界（整数、范围不大），并解释为什么它是 O(n)。
#
# 程序分析：不做元素间比较，而是统计每个值出现的次数，再按值从小到大填回数组。
#           「比较排序」的下界是 O(n log n)，计数排序能突破，是因为它利用了
#           「值是有限的整数」这个额外信息，代价是需要 O(k) 的额外空间（k 是值域）。


def counting_sort(nums):
    """稳定版的计数排序（负数也支持）。"""
    if not nums:
        return []

    lo, hi = min(nums), max(nums)
    size = hi - lo + 1
    counts = [0] * size

    # 第 1 遍：统计次数
    for x in nums:
        counts[x - lo] += 1

    # 把次数换算成「结束位置」，这样倒序填充才能保持稳定
    for i in range(1, size):
        counts[i] += counts[i - 1]

    output = [0] * len(nums)
    # 第 2 遍：倒序遍历原数组，按位置放回（保持稳定）
    for x in reversed(nums):
        counts[x - lo] -= 1
        output[counts[x - lo]] = x

    return output


data = [4, 2, 2, 8, 3, 3, 1]
print('原始:', data)

lo, hi = min(data), max(data)
counts = {}
for x in data:
    counts[x] = counts.get(x, 0) + 1
print(f'统计（值域 {lo}~{hi}）:', dict(sorted(counts.items())))

print('结果:', counting_sort(data))
print('与内置排序一致:', counting_sort(data) == sorted(data))

# 1) 支持负数
negative = [-3, 5, -1, 0, -3, 2]
print('\n含负数:', negative, '->', counting_sort(negative))

# 2) 稳定性验证：按「分数」排序，保留原始顺序
def counting_sort_stable_items(items, key):
    if not items:
        return []
    values = [key(it) for it in items]
    lo, hi = min(values), max(values)
    size = hi - lo + 1
    counts = [0] * size
    for v in values:
        counts[v - lo] += 1
    for i in range(1, size):
        counts[i] += counts[i - 1]
    output = [None] * len(items)
    for i in range(len(items) - 1, -1, -1):        # 倒序保证稳定
        v = values[i] - lo
        counts[v] -= 1
        output[counts[v]] = items[i]
    return output


students = [('张三', 90), ('李四', 85), ('王五', 90), ('赵六', 85)]
sorted_students = counting_sort_stable_items(students, key=lambda s: s[1])
print('\n稳定性验证:')
print('  原顺序:', students)
print('  排序后:', sorted_students)
print('  同为 90 分的张三、王五保持原先后顺序')

# 3) 适用边界：值域小才划算，值域巨大时会浪费大量内存
def memory_estimate(nums):
    if not nums:
        return 0
    return max(nums) - min(nums) + 1


small = list(range(100))
print('\nsmall 值域大小:', memory_estimate(small), '（元素个数 100，额外空间合理）')
print('若数据是 [1, 10000000]，值域大小:', memory_estimate([1, 10000000]),
      '（只需存 2 个元素却要开这么大的计数数组，明显不划算）')

# 4) 与比较排序的复杂度对比
print('\n复杂度对比:')
print('  计数排序     O(n + k)，k 为值域大小')
print('  比较排序下界 O(n log n)')
print('  所以 k 远小于 n log n 时才划算')

# 5) 变体：桶排序与基数排序都是基于「分配-收集」的思想，可处理更大范围
print('\n延伸: 值域大时可用桶排序（按区间分桶）或基数排序（按每一位分别计数排序）')
