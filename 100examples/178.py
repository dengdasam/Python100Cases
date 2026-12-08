# 题目：OrderedDict 与 deque
# 两个都要注意「现在还需要吗」：
#
# OrderedDict
#   - 3.7 起普通 dict 也保证插入顺序，所以「保序」不再是它的理由
#   - 它仍然独有的能力：move_to_end、popitem(last=False)、顺序敏感的比较
#   - 做 LRU 缓存时它是最简洁的实现
#
# deque（双端队列）
#   - 两端插入/删除都是 O(1)，list 的 pop(0) 是 O(n)
#   - 支持 maxlen，满了自动从另一端挤出（做「最近 N 条」超方便）
#   - rotate / extendleft 是 list 没有的

from collections import OrderedDict, deque
import time


class LRUCache:
    """用 OrderedDict 实现 LRU：最近用过的移到末尾，超容就挤掉头部。"""

    def __init__(self, capacity):
        self.cap = capacity
        self.data = OrderedDict()
        self.hits = 0
        self.misses = 0

    def get(self, key):
        if key not in self.data:
            self.misses += 1
            return None
        self.data.move_to_end(key)        # 标记为最近使用
        self.hits += 1
        return self.data[key]

    def put(self, key, value):
        if key in self.data:
            self.data.move_to_end(key)
        self.data[key] = value
        if len(self.data) > self.cap:
            evicted = self.data.popitem(last=False)   # 挤出最久未用
            return evicted
        return None

    def keys(self):
        return list(self.data)


def deque_running_max(nums, k):
    """单调队列求滑动窗口最大值，O(n)。"""
    dq = deque()          # 存下标
    out = []
    for i, x in enumerate(nums):
        while dq and nums[dq[-1]] <= x:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()
        if i >= k - 1:
            out.append(nums[dq[0]])
    return out


def deque_palindrome_check(s):
    """双端队列检查回文：两端同时弹出比较。"""
    dq = deque(ch for ch in s.lower() if ch.isalnum())
    while len(dq) > 1:
        if dq.popleft() != dq.pop():
            return False
    return True


if __name__ == '__main__':
    print('=== 1. 普通 dict 已经保序（3.7+）===')
    d = {}
    for k in ('c', 'a', 'b'):
        d[k] = 1
    print('  dict 插入顺序:', list(d))
    print('  所以 OrderedDict 用于「保序」已无必要')
    print()

    print('=== 2. OrderedDict 仍独有的能力 ===')
    od = OrderedDict([('a', 1), ('b', 2), ('c', 3)])
    print('  初始:', list(od.items()))
    od.move_to_end('a')
    print('  move_to_end("a"):', list(od.items()))
    od.move_to_end('c', last=False)
    print('  move_to_end("c", last=False):', list(od.items()))
    print('  popitem(last=False):', od.popitem(last=False), ' 剩下', list(od))
    print()

    print('=== 3. 顺序敏感的比较 ===')
    o1 = OrderedDict([('a', 1), ('b', 2)])
    o2 = OrderedDict([('b', 2), ('a', 1)])
    d1 = {'a': 1, 'b': 2}
    d2 = {'b': 2, 'a': 1}
    print('  OrderedDict 顺序不同 -> 相等?', o1 == o2, '<- 顺序不同就不相等')
    print('  普通 dict 顺序不同   -> 相等?', d1 == d2, '<- 普通 dict 不看顺序')
    print()

    print('=== 4. LRU 缓存实现 ===')
    cache = LRUCache(3)
    ops = [
        ('put', 'a', 1), ('put', 'b', 2), ('put', 'c', 3),
        ('get', 'a', None), ('put', 'd', 4),
        ('get', 'b', None), ('get', 'c', None),
        ('put', 'e', 5),
    ]
    for op, k, v in ops:
        if op == 'put':
            ev = cache.put(k, v)
            note = f'  淘汰 {ev}' if ev else ''
            print(f'  put({k!r},{v})  当前 keys={cache.keys()}{note}')
        else:
            r = cache.get(k)
            print(f'  get({k!r}) = {r}  当前 keys={cache.keys()}')
    print(f'  命中 {cache.hits} 次，未命中 {cache.misses} 次，命中率 {cache.hits / (cache.hits + cache.misses):.0%}')
    print()

    print('=== 5. deque 的 O(1) 双端操作 ===')
    dq = deque([2, 3, 4])
    dq.appendleft(1)
    dq.append(5)
    print('  操作后:', list(dq))
    print('  popleft:', dq.popleft(), ' pop:', dq.pop(), ' 剩', list(dq))
    dq.extendleft([0, -1])           # 注意：逐个 appendleft，顺序会反
    print('  extendleft([0,-1]):', list(dq), '<- 变成 -1,0 顺序')
    dq.rotate(1)
    print('  rotate(1):', list(dq), ' rotate(-1):', (dq.rotate(-1), list(dq))[1])
    print()

    print('=== 6. maxlen：自动丢弃旧数据 ===')
    recent = deque(maxlen=3)
    for i in range(1, 7):
        recent.append(i)
        print(f'  append({i}) -> {list(recent)}')
    print('  典型用途：保留最近 N 条日志 / 最近 N 次请求时间')
    print()

    print('=== 7. 性能对比：list.pop(0) vs deque.popleft() ===')
    n = 50000
    lst = list(range(n))
    t0 = time.perf_counter()
    while lst:
        lst.pop(0)
    list_cost = time.perf_counter() - t0

    dqq = deque(range(n))
    t0 = time.perf_counter()
    while dqq:
        dqq.popleft()
    deque_cost = time.perf_counter() - t0
    print(f'  list.pop(0) 全部弹空 {n} 次: {list_cost * 1000:.1f} ms')
    print(f'  deque.popleft() 全部弹空 {n} 次: {deque_cost * 1000:.1f} ms')
    print(f'  deque 快约 {list_cost / deque_cost:.0f} 倍')
    print()

    print('=== 8. 滑动窗口最大值 ===')
    nums = [1, 3, -1, -3, 5, 3, 6, 7]
    print('  数组:', nums)
    print('  k=3 的窗口最大值:', deque_running_max(nums, 3))
    print()

    print('=== 9. 回文检查 ===')
    for s in ['A man, a plan, a canal: Panama', 'race a car', '上海自来水来自海上']:
        print(f'  {s!r:40} -> {deque_palindrome_check(s)}')
    print()

    print('=== 10. deque 的其他用法 ===')
    dq2 = deque('abc')
    print('  从字符串构造:', list(dq2))
    print('  index / count:', dq2.index('b'), dq2.count('a'))
    dq2.insert(1, 'X')
    print('  insert(1,"X"):', list(dq2), '<- insert 是 O(n)，别频繁用')
    dq2.remove('X')
    print('  remove("X"):', list(dq2))
    dq2.clear()
    print('  clear:', list(dq2))
