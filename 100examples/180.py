# 题目：itertools 组合与排列
# itertools 全部是「惰性迭代器」：不占内存，但与 list 不同不能重复遍历。
# 三大类：
#   组合类：product / permutations / combinations / combinations_with_replacement
#   无限类：count / cycle / repeat
#   流处理：chain / groupby / islice / dropwhile / takewhile / zip_longest

import itertools as it
from collections import Counter


def demo_combinators():
    items = ['a', 'b', 'c']
    return {
        'product (笛卡尔积，可重复)': list(it.product(items, repeat=2)),
        'permutations (排列，有序)': list(it.permutations(items, 2)),
        'combinations (组合，无序)': list(it.combinations(items, 2)),
        'combinations_with_replacement (可重复组合)': list(
            it.combinations_with_replacement(items, 2)),
    }


def demo_counts():
    n = 4
    return {
        'product 2 位共': len(list(it.product('ab', repeat=n))),
        'permutations 4 取 2': len(list(it.permutations(range(n), 2))),
        'combinations 4 取 2': len(list(it.combinations(range(n), 2))),
        'combinations_with_replacement 4 取 2': len(list(
            it.combinations_with_replacement(range(n), 2))),
    }


def demo_infinite():
    """无限迭代器必须配合 islice 截断。"""
    out = {}
    out['count(10, step=2) 前 5 个'] = list(it.islice(it.count(10, 2), 5))
    out['cycle("ab") 前 7 个'] = list(it.islice(it.cycle('ab'), 7))
    out['repeat("x", 3)'] = list(it.repeat('x', 3))
    # repeat 带 times 时是有限的
    out['repeat 无限 + islice'] = list(it.islice(it.repeat(1), 4))
    return out


def demo_stream():
    out = {}
    out['chain 拼接'] = list(it.chain([1, 2], (3, 4), 'ab'))
    out['chain.from_iterable 展平'] = list(it.chain.from_iterable([[1, 2], [3], [4, 5]]))

    data = [1, 2, 3, 10, 11, 12, 20]
    # groupby 只能合并「相邻」的相同键，必须先排序
    out['groupby 未排序'] = [(k, list(g)) for k, g in it.groupby(data, key=lambda x: x // 10)]
    sorted_data = sorted(data)
    out['groupby 排序后'] = [(k, list(g)) for k, g in it.groupby(sorted_data, key=lambda x: x // 10)]

    out['takewhile (<10)'] = list(it.takewhile(lambda x: x < 10, data))
    out['dropwhile (<10)'] = list(it.dropwhile(lambda x: x < 10, data))
    out['zip_longest'] = list(it.zip_longest([1, 2, 3], 'ab', fillvalue='-'))
    out['accumulate'] = list(it.accumulate([1, 2, 3, 4]))
    out['accumulate (max)'] = list(it.accumulate([3, 1, 4, 1, 5], max))
    out['pairwise (3.10+)'] = list(it.pairwise([1, 2, 3, 4])) if hasattr(it, 'pairwise') \
        else list(zip([1, 2, 3, 4], [2, 3, 4]))
    return out


def flatten_deep(nested):
    """递归展平，itertools 只能展平一层。"""
    for item in nested:
        if isinstance(item, (list, tuple)):
            yield from flatten_deep(item)
        else:
            yield item


def sliding_window(seq, n):
    """滑动窗口：itertools 里没有现成的（3.12 才有 batched，但仍非窗口）。"""
    its = it.tee(seq, n)
    for i, it_ in enumerate(its):
        for _ in range(i):
            next(it_, None)
    return zip(*its)


def round_robin(*iterables):
    """轮流从多个可迭代对象取值，用 cycle 实现。"""
    pending = len(iterables)
    nexts = it.cycle(iter(it).__next__ for it in iterables)
    while pending:
        try:
            for nxt in nexts:
                yield nxt()
        except StopIteration:
            pending -= 1
            nexts = it.cycle(it.islice(nexts, pending))


if __name__ == '__main__':
    print('=== 1. 四种组合方式 ===')
    for k, v in demo_combinators().items():
        print(f'  {k}')
        print(f'    {v}')
    print()

    print('=== 2. 数量规律 ===')
    counts = demo_counts()
    for k, v in counts.items():
        print(f'  {k:38} {v}')
    print('  规律：')
    print('    permutations(n,k)  = n!/(n-k)!')
    print('    combinations(n,k)  = n!/(k!(n-k)!)')
    print('    product(n,k)       = n^k')
    print('    combinations_with_replacement(n,k) = C(n+k-1, k)')
    import math
    n, k = 4, 2
    print(f'  验证 n={n}, k={k}:')
    print('    permutations =', math.perm(n, k), ' combinations =', math.comb(n, k),
          ' product =', n ** k, ' cwr =', math.comb(n + k - 1, k))
    print()

    print('=== 3. 无限迭代器 ===')
    for k, v in demo_infinite().items():
        print(f'  {k:32} {v}')
    print('  注意：不使用 islice 而直接 list(count()) 会把内存吃满')
    print()

    print('=== 4. 流处理 ===')
    for k, v in demo_stream().items():
        print(f'  {k}')
        print(f'    {v}')
    print()

    print('=== 5. groupby 的坑（重点）===')
    print('  groupby 只合并相邻的相同键，这是它和 SQL GROUP BY 最大的区别')
    words = ['apple', 'avocado', 'banana', 'blueberry', 'cherry', 'apricot']
    print('  原始顺序:', words)
    print('  直接 groupby 按首字母:', [(k, list(g)) for k, g in it.groupby(words, key=lambda w: w[0])])
    print('  排序之后再 groupby  :', [(k, list(g)) for k, g in it.groupby(sorted(words), key=lambda w: w[0])])
    print('  想要全局分组，应该用 defaultdict 而非 groupby')
    from collections import defaultdict
    g = defaultdict(list)
    for w in words:
        g[w[0]].append(w)
    print('  defaultdict 结果    :', dict(g))
    print()

    print('=== 6. 深度展平 ===')
    nested = [1, [2, [3, [4, 5]], 6], 7, [[8]]]
    print('  嵌套:', nested)
    print('  chain.from_iterable 只展平一层:', list(it.chain.from_iterable(
        x if isinstance(x, (list, tuple)) else [x] for x in nested)))
    print('  递归生成器完整展平          :', list(flatten_deep(nested)))
    print()

    print('=== 7. 滑动窗口 ===')
    print('  [1..6] 窗口 3:', list(sliding_window([1, 2, 3, 4, 5, 6], 3)))
    print('  tee 的原理是先复制出 n 个副本，再各自错位')
    print()

    print('=== 8. 轮流取值 ===')
    print('  round_robin("AB", "xyz", "12"):',
          list(round_robin('AB', 'xyz', '12')))
    print()

    print('=== 9. 实际应用：批量分块 ===')
    data = list(range(1, 11))
    def chunked(seq, size):
        it_ = iter(seq)
        while True:
            batch = list(it.islice(it_, size))
            if not batch:
                return
            yield batch
    for i, batch in enumerate(chunked(data, 3), 1):
        print(f'  第 {i} 批: {batch}')
    print('  这是批量写数据库 / 分批调 API 的标准写法')
    print()

    print('=== 10. 实际应用：找出所有组合中满足条件的 ===')
    prices = {'键盘': 300, '鼠标': 90, '显示器': 1200, '支架': 150}
    budget = 500
    hits = [(combo, sum(prices[n] for n in combo))
            for r in range(1, len(prices) + 1)
            for combo in it.combinations(prices, r)
            if sum(prices[n] for n in combo) <= budget]
    hits.sort(key=lambda x: -x[1])
    print(f'  预算 {budget} 元，最优的 3 个方案:')
    for combo, total in hits[:3]:
        print(f'    {combo} = {total} 元')
    print()

    print('=== 11. 惰性 vs 列表 ===')
    lazy = it.permutations(range(10), 10)
    print('  permutations(10, 10) 是迭代器，不占内存')
    print('  前 3 个:', list(it.islice(lazy, 3)))
    print('  总数量:', math.factorial(10), '个（如果全展开会占用大量内存）')
