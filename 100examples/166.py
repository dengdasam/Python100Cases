# 题目：区间合并与调度问题
# 区间问题的统一套路：先按起点排序，然后一趟扫描，判断「当前区间是否与上一个重叠」。
# 重叠判定：cur.start <= prev.end （闭区间）
# 三兄弟题型：
#   1. 合并重叠区间
#   2. 插入新区间
#   3. 求最大重叠数 / 会议室数量

from operator import itemgetter


def merge(intervals):
    """合并所有重叠区间，闭区间 [1,3] 与 [3,5] 视为重叠。"""
    if not intervals:
        return []
    intervals = sorted(intervals, key=itemgetter(0))
    out = [list(intervals[0])]
    for s, e in intervals[1:]:
        if s <= out[-1][1]:                 # 有交集（含端点相接）
            out[-1][1] = max(out[-1][1], e)  # 取较大右端，不能直接赋 e
        else:
            out.append([s, e])
    return [tuple(x) for x in out]


def merge_open(intervals):
    """开区间版本：[1,3) 与 [3,5) 不算重叠，可以首尾相接。"""
    if not intervals:
        return []
    intervals = sorted(intervals, key=itemgetter(0))
    out = [list(intervals[0])]
    for s, e in intervals[1:]:
        if s < out[-1][1]:                  # 严格小于才合并
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return [tuple(x) for x in out]


def insert(intervals, new):
    """在已排序的不重叠区间里插入一个新区间，返回合并结果。"""
    out = []
    i = 0
    n = len(intervals)
    # 1. 左端完全不重叠的直接放进去
    while i < n and intervals[i][1] < new[0]:
        out.append(intervals[i])
        i += 1
    # 2. 与 new 重叠的，合并成一个更大的区间
    s, e = new
    while i < n and intervals[i][0] <= e:
        s = min(s, intervals[i][0])
        e = max(e, intervals[i][1])
        i += 1
    out.append((s, e))
    # 3. 剩下的右端直接接上
    out.extend(intervals[i:])
    return out


def max_overlap(intervals):
    """最大重叠数（会议室数量问题）：把起点记为 +1、终点记为 -1，排序后累加。"""
    events = []
    for s, e in intervals:
        events.append((s, 1))
        events.append((e, -1))            # 闭区间，终点在起点之前处理需改成 (e, -1) 先排
    # 同一时刻先处理 -1 再 +1，才能让 [1,3] 与 [3,5] 算作可复用
    events.sort(key=lambda x: (x[0], x[1]))
    cur = best = 0
    peak_at = None
    for t, d in events:
        cur += d
        if cur > best:
            best = cur
            peak_at = t
    return best, peak_at


def total_covered(intervals):
    """合并后的总覆盖长度。"""
    return sum(e - s for s, e in merge(intervals))


def find_gaps(intervals, lo, hi):
    """在 [lo, hi] 范围内找出未被覆盖的空隙。"""
    gaps = []
    cursor = lo
    for s, e in merge(intervals):
        if s > cursor:
            gaps.append((cursor, min(s, hi)))
        cursor = max(cursor, e)
        if cursor >= hi:
            break
    if cursor < hi:
        gaps.append((cursor, hi))
    return gaps


def intersect_two(a, b):
    """求两组区间的交集。"""
    a, b = merge(a), merge(b)
    out = []
    i = j = 0
    while i < len(a) and j < len(b):
        lo = max(a[i][0], b[j][0])
        hi = min(a[i][1], b[j][1])
        if lo <= hi:
            out.append((lo, hi))
        if a[i][1] < b[j][1]:
            i += 1
        else:
            j += 1
    return out


def show(intervals):
    return ' '.join(f'[{s},{e}]' for s, e in intervals)


if __name__ == '__main__':
    case1 = [(1, 3), (2, 6), (8, 10), (15, 18)]
    print('=== 合并重叠区间 ===')
    print('  输入:', show(case1))
    print('  合并:', show(merge(case1)))
    print()

    case2 = [(1, 4), (4, 5), (5, 9), (12, 15)]
    print('  端点相接:', show(case2))
    print('  闭区间合并:', show(merge(case2)), '（[1,4] 与 [4,5] 有公共点 4）')
    print('  开区间合并:', show(merge_open(case2)), '（半开区间可首尾相接）')
    print()

    case3 = [(5, 7), (1, 10), (3, 4)]
    print('  乱序输入:', show(case3))
    print('  合并    :', show(merge(case3)), '（[1,10] 完全包含其他两个）')
    print()

    print('=== 插入新区间 ===')
    base = [(1, 2), (3, 5), (6, 7), (8, 10), (12, 16)]
    print('  原区间:', show(base))
    for new in [(4, 8), (0, 1), (11, 13), (20, 25), (2, 3)]:
        print(f'  插入 [{new[0]},{new[1]}]: {show(insert(base, new))}')
    print()

    print('=== 最大重叠数（会议室问题）===')
    meetings = [(9, 11), (9, 10), (10, 12), (11, 13), (13, 15)]
    print('  会议:', show(meetings))
    n, at = max_overlap(meetings)
    print(f'  最少需要 {n} 个会议室（峰值出现在时刻 {at}）')
    print()

    # 手工验证峰值：9-10 有 2 场，10-11 有 (9,11)(10,12) = 2 场
    # 11-12 有 (10,12)(11,13) = 2 场，13 恰好 (11,13) 结束、(13,15) 开始 -> 1 场
    print('  验证：任一时刻同时进行的会议最多 2 场')
    print()

    print('=== 总覆盖长度 ===')
    for iv in ([(1, 5)], [(1, 3), (2, 6)], [(1, 2), (10, 20)]):
        print(f'  {show(iv):22} -> 覆盖 {total_covered(iv)}')
    print()

    print('=== 找空隙 ===')
    busy = [(2, 4), (6, 8), (10, 11)]
    print('  已占用:', show(busy), ' 范围 [0, 14]')
    print('  空闲  :', show(find_gaps(busy, 0, 14)))
    print()

    print('=== 求交 ===')
    a = [(1, 5), (8, 12)]
    b = [(3, 9), (11, 15)]
    print('  A:', show(a))
    print('  B:', show(b))
    print('  A∩B:', show(intersect_two(a, b)))
    print()

    print('=== 边界情况 ===')
    print('  空列表      :', merge([]))
    print('  单区间      :', merge([(3, 5)]))
    print('  全部相同    :', merge([(1, 1), (1, 1), (1, 1)]))
    print('  单点区间合并:', merge([(1, 2), (2, 2), (2, 3)]))
    print('  倒序区间(非法):', merge([(5, 3)]), '<- 不作校验，调用方保证 start<=end')
