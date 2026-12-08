# -*- coding: utf-8 -*-
"""183. heapq 优先队列

知识点：
  1. 最小堆的基本操作：heappush / heappop / heapify / heapreplace
  2. Python 只有最小堆，要最大堆就给元素取负
  3. 元组入堆：按第一个元素排序，能带“优先级 + 数据”
  4. nlargest / nsmallest 比全排序更快
  5. merge 合并多个有序流（Top-K 合并、外排）
  6. 自定义对象入堆要提供 __lt__，或用 (优先级, 序号) 包装
"""

import heapq


# --------------------------------------------------------------- 基础操作
def demo_basic():
    nums = [5, 7, 9, 1, 3]
    heapq.heapify(nums)          # 原地建堆，O(n)
    print('  heapify 后   ', nums, '（只保证 a[0] 最小）')
    print('  heappop      ', heapq.heappop(nums))
    print('  剩余         ', nums)
    heapq.heappush(nums, 2)
    print('  push 2 后    ', nums)
    print('  heap[0] 偷看 ', nums[0], '（不弹出）')

    # pushpop：先压后弹，比 push+pop 少一次调整
    print('  heappushpop  ', heapq.heappushpop(nums, 0), '→', nums)

    # heapreplace：先弹最小的再压入新的
    print('  heapreplace  ', heapq.heapreplace(nums, 4), '→', nums)


def demo_max_heap():
    """最大堆：入堆取负，出堆再取负还原。"""
    vals = [5, 1, 9, 3, 7]
    neg = [-v for v in vals]
    heapq.heapify(neg)
    out = [-heapq.heappop(neg) for _ in range(len(neg))]
    print('  原始   ', vals)
    print('  最大堆序', out)


def demo_tuple_priority():
    """元组入堆：先比第一项，相等再比第二项。"""
    tasks = []
    # (优先级, 任务名) —— 优先级数字小 = 更紧急
    heapq.heappush(tasks, (2, '写周报'))
    heapq.heappush(tasks, (1, '修线上 bug'))
    heapq.heappush(tasks, (3, '看文档'))
    heapq.heappush(tasks, (2, '回邮件'))
    print('  出队顺序：')
    while tasks:
        p, name = heapq.heappop(tasks)
        print(f'    P{p}  {name}')

    # 陷阱：如果优先级相同，会去比较任务名。若数据部分不可比较就报错。
    bad = []
    try:
        heapq.heappush(bad, (1, {'a': 1}))
        heapq.heappush(bad, (1, {'b': 2}))   # 字典之间不能比大小
    except TypeError as e:
        print('  不可比较的对象入同优先级堆会报错:', e)

    # 解法：加一个单调递增的序号，保证第二项唯一且可比较
    seq = 0
    fixed = []
    for item in [{'a': 1}, {'b': 2}]:
        heapq.heappush(fixed, (1, seq, item))
        seq += 1
    print('  加序号后正常出队', [heapq.heappop(fixed)[2] for _ in range(len(fixed))])


# -------------------------------------------------------- nlargest/nsmallest
def demo_topk():
    scores = [('张三', 88), ('李四', 95), ('王五', 72), ('赵六', 95),
              ('钱七', 61), ('孙八', 79)]
    print('  全部         ', scores)
    print('  前三（分数）  ', heapq.nlargest(3, scores, key=lambda x: x[1]))
    print('  后二（分数）  ', heapq.nsmallest(2, scores, key=lambda x: x[1]))

    # nlargest 内部也是堆，k 很小时比 sorted 快很多
    import random
    random.seed(42)
    big = [random.randint(0, 10 ** 6) for _ in range(200000)]
    import time
    t0 = time.perf_counter()
    a = heapq.nlargest(5, big)
    t1 = time.perf_counter()
    b = sorted(big, reverse=True)[:5]
    t2 = time.perf_counter()
    print('  20 万元素取前 5')
    print('    nlargest 结果', a, f'{t1 - t0:.4f}s')
    print('    sorted   结果', b, f'{t2 - t1:.4f}s')
    print('    结果一致     ', a == b)


# ------------------------------------------------------------------ merge
def demo_merge():
    """merge 合并多个已排序序列，输出整体有序，且内存只占 O(k)。"""
    a = [1, 4, 7, 10]
    b = [2, 5, 8, 11]
    c = [3, 6, 9, 12]
    print('  a', a, ' b', b, ' c', c)
    print('  merge     ', list(heapq.merge(a, b, c)))
    print('  reverse   ', list(heapq.merge(a, b, c, reverse=True)))
    print('  带 key    ',
          list(heapq.merge(['bb', 'dd'], ['a', 'ccc'], key=len)))

    # 实用：多个日志文件按时间合并（模拟外排序）
    logs1 = ['08:01 A', '08:05 C']
    logs2 = ['08:02 B', '08:09 D']
    print('  日志归并  ', list(heapq.merge(logs1, logs2)))


# -------------------------------------------------------------- 多个元素
def demo_k_way():
    """从 k 个有序数组中取最小的若干个：k 路归并 + 提前停止。"""
    lists = [
        [1, 10, 20, 30],
        [2, 11, 21, 31],
        [3, 12, 22, 32],
        [4, 13, 23, 33],
    ]
    first5 = []
    for v in heapq.merge(*lists):
        first5.append(v)
        if len(first5) == 5:
            break
    print('  4 路归并前 5 个', first5)


# ------------------------------------------------------------ 结构体入堆
class Job:
    """自定义对象入堆需要实现 __lt__。"""

    def __init__(self, name, pri):
        self.name = name
        self.pri = pri

    def __lt__(self, other):
        return self.pri < other.pri

    def __repr__(self):
        return f'Job({self.name}, {self.pri})'


def demo_custom_object():
    jobs = [Job('A', 5), Job('B', 1), Job('C', 3), Job('D', 1)]
    heapq.heapify(jobs)
    print('  Job 堆排序', [heapq.heappop(jobs) for _ in range(len(jobs))])


# -------------------------------------------------------------- 实际应用
def demo_case():
    """演示一个带延迟的任务调度器：睡眠期间不占用 CPU。"""
    import time
    now = 0.0
    events = [
        (now + 5, '发测试报告'),
        (now + 1, '刷新缓存'),
        (now + 3, '拉取行情'),
        (now + 3, '健康检查'),
        (now + 8, '数据库备份'),
    ]
    heapq.heapify(events)

    print('  模拟调度（时间单位：秒）')
    while events:
        t, task = heapq.heappop(events)
        print(f'    t={t:>4.1f}  {task}')

    # 求中位数：用一个最大堆（左半）＋一个最小堆（右半），插入 O(log n)
    class MedianFinder:
        def __init__(self):
            self.lo = []   # 存负值 → 最大堆
            self.hi = []   # 最小堆

        def add(self, x):
            heapq.heappush(self.lo, -x)
            heapq.heappush(self.hi, -heapq.heappop(self.lo))
            if len(self.hi) > len(self.lo):
                heapq.heappush(self.lo, -heapq.heappop(self.hi))

        def median(self):
            if len(self.lo) > len(self.hi):
                return -self.lo[0]
            return (-self.lo[0] + self.hi[0]) / 2

    mf = MedianFinder()
    for x in [5, 15, 1, 3]:
        mf.add(x)
        print(f'    加入 {x:>2} 后中位数 = {mf.median()}')


def main():
    print('=== 1. 最小堆基础操作 ===')
    demo_basic()
    print('=== 2. 最大堆：取负技巧 ===')
    demo_max_heap()
    print('=== 3. 元组优先级 ===')
    demo_tuple_priority()
    print('=== 4. Top-K：nlargest / nsmallest ===')
    demo_topk()
    print('=== 5. merge 归并有序流 ===')
    demo_merge()
    print('=== 6. K 路归并提前停止 ===')
    demo_k_way()
    print('=== 7. 自定义对象入堆 ===')
    demo_custom_object()
    print('=== 8. 应用：调度器与流式中位数 ===')
    demo_case()


if __name__ == '__main__':
    main()
