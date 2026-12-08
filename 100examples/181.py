# 题目：itertools 迭代器工具
# 上一题讲组合，这一题讲「控制迭代行为」的工具：
#   islice    切片（不能用在普通切片上时）
#   filterfalse  取反过滤
#   starmap   解包后传给函数
#   compress  按掩码筛选
#   tee       复制迭代器
#   dropwhile / takewhile  条件截断
#
# 核心认知：所有 itertools 都返回迭代器。
# 一旦消费过就空了，需要重复遍历必须先转 list 或 tee 复制。

import itertools as it
import operator


def demo_islice():
    data = range(100)
    return {
        'list[10:20] 用 islice': list(it.islice(data, 10, 20)),
        '前 5 个': list(it.islice(data, 5)),
        '每 2 个取 1 个': list(it.islice(data, 0, 20, 2)),
        '从第 90 到末尾': list(it.islice(data, 90, None)),
        '负数不支持': 'islice 不接受负索引',
    }


def demo_filter():
    nums = list(range(1, 13))
    return {
        '原始': nums,
        '偶数 filter': list(filter(lambda x: x % 2 == 0, nums)),
        '奇数 filterfalse': list(it.filterfalse(lambda x: x % 2 == 0, nums)),
        '压缩 compress': list(it.compress(nums, [i % 3 == 0 for i in range(len(nums))])),
    }


def demo_starmap():
    pairs = [(2, 3), (3, 2), (4, 0.5)]
    # map 传元组会报错，starmap 自动解包
    return {
        'starmap(pow)': list(it.starmap(pow, pairs)),
        'starmap(operator.add)': list(it.starmap(operator.add, [(1, 2), (3, 4)])),
        '对比 map 需要写 lambda': list(map(lambda p: pow(*p), pairs)),
    }


def demo_tee():
    """tee 复制迭代器，但会缓存——n 越大内存越高，慎用。"""
    original = iter(range(5))
    a, b = it.tee(original, 2)
    return {
        '第一份': list(a),
        '第二份': list(b),
        '原迭代器已被消费完': list(original),
    }


def demo_grouping():
    """把连续相同元素分段（比 groupby 更贴近常见需求）。"""
    data = [1, 1, 2, 3, 3, 3, 1, 1]
    groups = [(k, len(list(g))) for k, g in it.groupby(data)]
    return groups


def demo_batching(data, size):
    """分批：数据库批量插入的标准写法。"""
    it_ = iter(data)
    while True:
        batch = list(it.islice(it_, size))
        if not batch:
            break
        yield batch


def demo_lookahead():
    """带前瞻的配对：判断每个元素后面是否还有更大的。"""
    data = [3, 1, 4, 1, 5, 9, 2, 6]
    a, b = it.tee(data)
    next(b, None)
    return [(x, y, x < y) for x, y in zip(a, b)]


def demo_roundrobin_weighted():
    """按权重轮流取值：媒体混播、AB 测试分流都用得上。"""
    def weighted_cycle(items_weights):
        # 每轮把所有元素展开成对应份数再循环
        pool = []
        for item, weight in items_weights:
            pool.extend([item] * weight)
        return it.cycle(pool)
    c = weighted_cycle([('A', 1), ('B', 2), ('C', 3)])
    return list(it.islice(c, 12))


if __name__ == '__main__':
    print('=== 1. islice 切片 ===')
    for k, v in demo_islice().items():
        print(f'  {k:22} {v}')
    print('  islice 是惰性的，不会先把整个 range 转成 list')
    print()

    print('=== 2. 过滤三兄弟 ===')
    for k, v in demo_filter().items():
        print(f'  {k:20} {v}')
    print('  filterfalse 就是 filter 的取反，省去写 not 的麻烦')
    print('  compress 用掩码筛选，比 filter 更灵活')
    print()

    print('=== 3. starmap（解包后调用）===')
    for k, v in demo_starmap().items():
        print(f'  {k:24} {v}')
    print('  map 收到元组时要自己解包，starmap 帮你做了')
    print()

    print('=== 4. tee 复制迭代器 ===')
    for k, v in demo_tee().items():
        print(f'  {k:20} {v}')
    print('  tee 内部维护缓存队列，副本之间进度差得越多，内存占用越高')
    print('  能用 list 就用 list，tee 主要用于流式场景')
    print()

    print('=== 5. 连续分段（run-length）===')
    data = [1, 1, 2, 3, 3, 3, 1, 1]
    print('  数据:', data)
    print('  连续分段:', demo_grouping())
    print('  可用于压缩：1,1,2,3,3,3,1,1 -> 1x2,2x1,3x3,1x2')
    print()

    print('=== 6. 分批处理 ===')
    for i, batch in enumerate(demo_batching(range(1, 13), 5), 1):
        print(f'  第 {i} 批: {batch}')
    print()

    print('=== 7. 前瞻配对 ===')
    for x, y, bigger in demo_lookahead():
        mark = '  ↑' if bigger else ''
        print(f'  {x} -> {y}{mark}')
    print()

    print('=== 8. 加权轮询 ===')
    print('  权重 A:1 B:2 C:3 的前 12 次分配:')
    print('  ', demo_roundrobin_weighted())
    print()

    print('=== 9. 消费迭代器的陷阱 ===')
    gen = (x * 2 for x in range(3))
    print('  第一次 list:', list(gen))
    print('  第二次 list:', list(gen), ' <- 已经空了！')
    print('  因为生成器是一次性的，消费完就没了')
    print()

    print('=== 10. 实用组合：读大文件按块处理 ===')
    def read_in_chunks(lines, size=3):
        it_ = iter(lines)
        while True:
            chunk = list(it.islice(it_, size))
            if not chunk:
                return
            yield chunk

    fake_lines = [f'line{i}' for i in range(1, 8)]
    for chunk in read_in_chunks(fake_lines):
        print(' ' * 2 + ' | '.join(chunk))
    print()

    print('=== 11. 常用函数速查 ===')
    table = [
        ('islice(it, n)', '取前 n 个'),
        ('islice(it, a, b)', '取 [a,b) 区间'),
        ('islice(it, a, b, s)', '步长为 s'),
        ('filterfalse(pred, it)', '保留 pred 为 False 的'),
        ('starmap(f, pairs)', '解包后调用 f(*pair)'),
        ('compress(data, mask)', '按布尔掩码筛选'),
        ('tee(it, n)', '复制成 n 个独立迭代器'),
        ('cycle(it)', '无限循环'),
        ('repeat(x, n)', '重复 n 次'),
        ('accumulate(it)', '前缀和'),
        ('batch (3.12+)', '官方分批，取代手写 islice 循环'),
    ]
    for call, desc in table:
        print(f'  {call:26} {desc}')
