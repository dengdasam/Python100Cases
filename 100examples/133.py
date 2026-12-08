# 实例133：堆排序与 heapq
#
# 题目：理解二叉堆的结构，手写建堆与排序，并掌握 heapq 的常用函数。
#
# 程序分析：堆是一棵完全二叉树，用数组存储：下标 i 的左右孩子是 2i+1 和 2i+2。
#           大顶堆：每个父节点都 >= 子节点，堆顶是最大值。
#           heapq 提供的却是「小顶堆」，需要大顶堆时取反值即可。

import heapq
import random

# 1) 手写大顶堆下沉操作
def sift_down(a, i, n):
    """从 i 开始向下调整，n 是堆的有效长度。"""
    while True:
        largest = i
        left = 2 * i + 1
        right = 2 * i + 2
        if left < n and a[left] > a[largest]:
            largest = left
        if right < n and a[right] > a[largest]:
            largest = right
        if largest == i:
            break
        a[i], a[largest] = a[largest], a[i]
        i = largest


def heap_sort(nums):
    a = nums[:]
    n = len(a)
    # 建堆：从最后一个非叶子节点向上调整
    for i in range(n // 2 - 1, -1, -1):
        sift_down(a, i, n)
    # 依次把堆顶（最大值）换到末尾，再缩小堆
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]
        sift_down(a, 0, end)
    return a


data = [38, 27, 43, 3, 9, 82, 10]
print('原始:', data)
print('堆排序:', heap_sort(data))

# 展示建堆过程
def build_heap_trace(nums):
    a = nums[:]
    n = len(a)
    print('  初始数组:', a)
    for i in range(n // 2 - 1, -1, -1):
        sift_down(a, i, n)
        print(f'  调整下标 {i} 后: {a}')
    return a


print('\n建堆过程（大顶堆）:')
build_heap_trace(data)

# 2) heapq 标准库：默认是小顶堆
heap = []
for x in [5, 1, 8, 3]:
    heapq.heappush(heap, x)
print('\nheappush 后:', heap)

print('连续弹出（升序）:', [heapq.heappop(heap) for _ in range(len(heap))])

# 3) 用 heapify 原地建堆，比逐个 push 快
arr = [5, 1, 8, 3, 9, 2]
heapq.heapify(arr)
print('heapify 后:', arr)

# 4) 取前 K 大：大顶堆技巧是取相反数
def top_k_largest(nums, k):
    heap = []
    for x in nums:
        heapq.heappush(heap, -x)           # 取反变成大顶堆
    return [-heapq.heappop(heap) for _ in range(k)]


nums = [3, 1, 4, 1, 5, 9, 2, 6]
print('\n前 3 大:', top_k_largest(nums, 3))
print('nlargest 直接支持:', heapq.nlargest(3, nums))
print('nsmallest:', heapq.nsmallest(3, nums))

# 5) 维护「最大的 K 个」而不必全排序：适合海量数据流
def streaming_top_k(stream, k):
    heap = []                              # 小顶堆，堆顶是当前 K 个里最小的
    for x in stream:
        if len(heap) < k:
            heapq.heappush(heap, x)
        elif x > heap[0]:
            heapq.heapreplace(heap, x)     # 弹出最小、压入新的
    return sorted(heap, reverse=True)


random.seed(7)
stream = [random.randint(1, 1000) for _ in range(20)]
print('\n数据流:', stream)
print('流中前 5 大:', streaming_top_k(stream, 5))

# 6) 带优先级的任务队列（元组比较：先比优先级，再比序号）
tasks = []
heapq.heappush(tasks, (2, '写文档'))
heapq.heappush(tasks, (1, '修 bug'))
heapq.heappush(tasks, (3, '开会'))
print('\n按优先级处理任务:')
while tasks:
    pri, name = heapq.heappop(tasks)
    print(f'  优先级 {pri}: {name}')

# 7) 合并多个有序序列
a = [1, 4, 7]
b = [2, 5, 8]
c = [3, 6, 9]
print('\n合并有序序列:', list(heapq.merge(a, b, c)))

# 8) 时间复杂度速记
print('\n时间复杂度:')
print('  建堆 heapify        O(n)')
print('  插入/弹出            O(log n)')
print('  取堆顶               O(1)')
print('  堆排序               O(n log n)')
