# -*- coding: utf-8 -*-
"""184. bisect 有序插入

知识点：
  1. bisect_left vs bisect_right 的区别（等于目标值时插左边还是右边）
  2. insort_left / insort_right 保持有序插入
  3. 用 bisect 做区间查找、分数段统计
  4. 用 bisect 按累计权重做加权随机
  5. 用 bisect 查版本/时间分桶、LRU 超时清理
  6. 为什么循环里反复 insort 是 O(n²)，该换什么结构
"""

import bisect
import random


# ------------------------------------------------------ left vs right
def demo_left_right():
    a = [1, 3, 3, 3, 5, 7]
    print('  数组         ', a)
    print('  bisect_left(3) ', bisect.bisect_left(a, 3), ' <- 第一个 3 的下标')
    print('  bisect_right(3)', bisect.bisect_right(a, 3), ' <- 最后一个 3 的下一个位置')
    print('  bisect_left(4) ', bisect.bisect_left(a, 4))
    print('  bisect_right(4)', bisect.bisect_right(a, 4), '（4 不在数组中时两者相同）')
    print('  bisect_left(0) ', bisect.bisect_left(a, 0), '（小于全部，插在开头）')
    print('  bisect_right(9)', bisect.bisect_right(a, 9), '（大于全部，插在末尾）')

    # 顺带一提：bisect 还有 lo / hi 参数，可只在区间内查找
    print('  区间 [1,4) 内找 3', bisect.bisect_left(a, 3, 1, 4))


def demo_insort():
    a = [1, 3, 5, 7]
    print('  初始       ', a)
    bisect.insort_left(a, 4)
    print('  insort 4 后', a)
    bisect.insort_right(a, 5)
    print('  insort 5 后', a, '（5 已存在，right 插在后面）')

    # 用 insort 做有序统计：成绩分档
    scores = [78, 92, 65, 88, 92, 55, 71]
    hist = []
    for s in scores:
        bisect.insort(hist, s)
        print(f'    插入 {s:>2} → {hist}')

    # 已有有序数组求第 k 小：O(1)
    print('  最小', hist[0], ' 最大', hist[-1], ' 中位', hist[len(hist) // 2])


# ---------------------------------------------------------- 区间查找
def demo_range_query():
    """comulative + bisect 做分段查找。"""
    # 分数段边界：<60 不及格，60~69 及格，70~79 中等，80~89 良好，>=90 优秀
    bounds = [60, 70, 80, 90]
    labels = ['不及格', '及格', '中等', '良好', '优秀']

    for s in [45, 59, 60, 69, 70, 85, 90, 100]:
        i = bisect.bisect_right(bounds, s)
        print(f'    {s:>3} 分 → {labels[i]}')


def demo_find_range():
    """在有序数组中找 [lo, hi) 区间内所有元素的位置。"""
    data = [1, 2, 2, 3, 5, 5, 5, 8, 9, 9]
    lo, hi = 2, 6
    left = bisect.bisect_left(data, lo)
    right = bisect.bisect_left(data, hi)
    print('  数组        ', data)
    print(f'  区间 [{lo}, {hi}) ', data[left:right])
    print('  下标范围     ', (left, right))

    # 找 5 出现的次数
    v = 5
    cnt = bisect.bisect_right(data, v) - bisect.bisect_left(data, v)
    print(f'  {v} 出现次数   ', cnt)


# ------------------------------------------------------- 加权随机抽样
def demo_weighted_choice():
    """按累计权重 + bisect 实现加权抽样（无需 random.choices 的额外开销）。"""
    items = ['A', 'B', 'C', 'D']
    weights = [1, 3, 5, 1]
    total = sum(weights)

    # 累计权重 [1, 4, 9, 10]
    cum = []
    acc = 0
    for w in weights:
        acc += w
        cum.append(acc)
    print('  选项    ', items)
    print('  权重    ', weights)
    print('  累计权重', cum)

    def pick(rng):
        # 在 [0, total) 里取一个点，落在哪个区间就选谁
        x = rng.uniform(0, total)
        return items[bisect.bisect_right(cum, x)]

    random.seed(7)
    rng = random.Random(7)
    samples = [pick(rng) for _ in range(10000)]
    print('  抽样 10000 次的分布：')
    for it in items:
        print(f'    {it}: {samples.count(it):>5}  '
              f'期望 {weights[items.index(it)] / total * 100:.0f}%  '
              f'实际 {samples.count(it) / 100:.1f}%')


# ----------------------------------------------------- 时间分桶 / 超时
def demo_bucket():
    """用 bisect 快速判断某个数值落在哪个桶。"""
    edges = [0, 100, 500, 1000, 5000]      # 每档的下界
    names = ['0-99', '100-499', '500-999', '1000-4999', '5000+']
    for v in [0, 50, 100, 499, 500, 999, 1000, 4999, 5000, 99999]:
        i = bisect.bisect_right(edges, v) - 1
        print(f'    {v:>6} → {names[i]}')


def demo_expire():
    """缓存超时清理：时间戳天然有序，用 bisect 找过期边界。"""
    # (时间戳, key)
    entries = [(100, 'a'), (105, 'b'), (110, 'c'), (120, 'd')]
    now = 112
    ttl = 5
    # 过期条件：ts < now - ttl = 107
    idx = bisect.bisect_left(entries, (now - ttl, ''))
    expired = entries[:idx]
    alive = entries[idx:]
    print('  条目        ', entries)
    print(f'  当前时间 {now}，TTL {ttl}s → 阈值 {now - ttl}')
    print('  应清理      ', expired)
    print('  仍有效      ', alive)


def demo_complexity():
    """insort 是 O(n) 的（要移动元素），循环插入是 O(n²)。"""
    import time

    n = 5000
    vals = list(range(n, 0, -1))

    t0 = time.perf_counter()
    arr = []
    for v in vals:
        bisect.insort(arr, v)
    t1 = time.perf_counter()

    arr2 = list(vals)
    t2 = time.perf_counter()
    arr2.sort()
    t3 = time.perf_counter()

    ins_ms = (t1 - t0) * 1000
    sort_ms = (t3 - t2) * 1000
    print(f'  n = {n}')
    print(f'    逐个 insort  {ins_ms:>8.3f} ms  （每次都搬元素，O(n²)）')
    print(f'    一次性 sort  {sort_ms:>8.3f} ms  （Timsort，O(n log n)）')
    print(f'    提速约       {ins_ms / max(sort_ms, 1e-6):>8.1f} 倍')
    print('    结果一致     ', arr == arr2)
    print('  结论：要一次性建有序表就用 sort；')
    print('        真需要频繁插删且保持有序，应换 heapq（只关心堆顶）或平衡树（第三方）。')


def main():
    print('=== 1. bisect_left vs bisect_right ===')
    demo_left_right()
    print('=== 2. insort 有序插入 ===')
    demo_insort()
    print('=== 3. 分数段查找 ===')
    demo_range_query()
    print('=== 4. 查找区间与计数 ===')
    demo_find_range()
    print('=== 5. 加权随机抽样 ===')
    demo_weighted_choice()
    print('=== 6. 数值分桶 ===')
    demo_bucket()
    print('=== 7. 缓存超时清理 ===')
    demo_expire()
    print('=== 8. 复杂度陷阱 ===')
    demo_complexity()


if __name__ == '__main__':
    main()
