# 实例136：队列与双端队列
#
# 题目：用 deque 实现队列与双端队列，并用队列解决滑动窗口最大值问题。
#
# 程序分析：队列是「先进先出」（FIFO）。用 list 实现队列时 pop(0) 是 O(n)，
#           因为要整体前移；collections.deque 两端操作都是 O(1)，是队列的标准选择。

from collections import deque

# 1) 基础操作
q = deque()
q.append('a')          # 入队（尾部）
q.append('b')
q.appendleft('z')      # 头部插入
print('队列:', q)
print('出队（头部）:', q.popleft())
print('出队（尾部）:', q.pop())
print('剩余:', q)

# 2) 固定长度队列：满了自动从另一端挤出（做「最近 N 条」很实用）
recent = deque(maxlen=3)
for i in range(6):
    recent.append(i)
    print(f'  追加 {i} 后: {list(recent)}')

# 3) 用队列做 BFS 遍历（层次遍历的基础）
def bfs(graph, start):
    visited = {start}
    queue = deque([start])
    order = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for nxt in graph[node]:
            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)
    return order


graph = {
    'A': ['B', 'C'],
    'B': ['A', 'D', 'E'],
    'C': ['A', 'F'],
    'D': ['B'],
    'E': ['B', 'F'],
    'F': ['C', 'E'],
}
print('\nBFS 从 A 出发:', bfs(graph, 'A'))

# 4) 滑动窗口最大值：单调队列 O(n)
def max_sliding_window(nums, k):
    """返回每个长度为 k 的窗口中的最大值。"""
    dq = deque()          # 存下标，对应值单调递减
    result = []
    for i, x in enumerate(nums):
        # 队首超出窗口范围就弹出
        if dq and dq[0] <= i - k:
            dq.popleft()
        # 队尾比当前值小的都没用了，弹出
        while dq and nums[dq[-1]] <= x:
            dq.pop()
        dq.append(i)
        # 窗口形成后开始记录
        if i >= k - 1:
            result.append(nums[dq[0]])
    return result


nums = [1, 3, -1, -3, 5, 3, 6, 7]
k = 3
print(f'\n数组: {nums}，窗口大小 {k}')
print('每个窗口的最大值:', max_sliding_window(nums, k))
print('校验: 窗口 [1,3,-1]最大3, [3,-1,-3]最大3, [-1,-3,5]最大5, [-3,5,3]最大5, [5,3,6]最大6, [3,6,7]最大7')

# 5) 循环队列：用固定长度数组实现，避免频繁扩容
class CircularQueue:
    def __init__(self, capacity):
        self.capacity = capacity
        self.buf = [None] * capacity
        self.head = 0
        self.size = 0

    def enqueue(self, item):
        if self.size == self.capacity:
            raise OverflowError('队列已满')
        self.buf[(self.head + self.size) % self.capacity] = item
        self.size += 1

    def dequeue(self):
        if self.size == 0:
            raise IndexError('队列为空')
        item = self.buf[self.head]
        self.buf[self.head] = None
        self.head = (self.head + 1) % self.capacity
        self.size -= 1
        return item

    def __repr__(self):
        items = [self.buf[(self.head + i) % self.capacity] for i in range(self.size)]
        return f'CircularQueue({items})'


cq = CircularQueue(3)
for ch in 'abc':
    cq.enqueue(ch)
print('\n循环队列:', cq)
print('出队:', cq.dequeue(), '->', cq)
cq.enqueue('d')
print('再入队 d ->', cq, '（d 从头部空出的位置绕回）')

# 6) list 实现队列的性能陷阱
import time

n = 20000
start = time.perf_counter()
lst = []
for i in range(n):
    lst.append(i)
while lst:
    lst.pop(0)                 # O(n) 的删除，整体 O(n²)
list_cost = time.perf_counter() - start

start = time.perf_counter()
dq = deque()
for i in range(n):
    dq.append(i)
while dq:
    dq.popleft()               # O(1)
deque_cost = time.perf_counter() - start

print(f'\n{n} 次出入队: list.pop(0) {list_cost * 1000:.1f} ms vs deque.popleft {deque_cost * 1000:.2f} ms')
