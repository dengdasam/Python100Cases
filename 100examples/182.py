# -*- coding: utf-8 -*-
"""182. itertools 累加与压缩

知识点：
  1. accumulate 的三种用法：默认求和 / 传入函数 / 传 initial
  2. pairwise（Python 3.10+）取相邻对，旧写法 zip(a, a[1:])
  3. zip_longest 补齐长度不等的序列，zip 会截断
  4. zip(strict=True)（3.10+）在长度不等时报错，替代静默截断
  5. compress 用布尔序列做筛选
  6. 这几个工具组合起来能写出很短的流式代码
"""

from itertools import accumulate, pairwise, zip_longest, compress
import operator


# ---------------------------------------------------------------- accumulate
def demo_basic():
    nums = [1, 2, 3, 4, 5]
    print('  原始       ', nums)
    print('  默认（加法）', list(accumulate(nums)))
    print('  乘法       ', list(accumulate(nums, operator.mul)))
    print('  最大值     ', list(accumulate([3, 1, 4, 1, 5, 9, 2], max)))
    print('  字符串拼接  ', list(accumulate(['a', 'b', 'c'])))
    # 自定义二元函数
    print('  交替加减    ',
          list(accumulate(nums, lambda a, b: a - b)))


def demo_initial():
    """initial 是 Python 3.8+ 的参数，作为第一个“种子”值。"""
    prices = [100, -30, 50, -20, 80]
    print('  收支流水   ', prices)
    print('  无 initial ', list(accumulate(prices)))
    print('  initial=0  ', list(accumulate(prices, initial=0)))

    # 实际意义：算账户余额曲线，起点余额 1000
    balance = list(accumulate(prices, initial=1000))
    print('  余额曲线   ', balance)


def demo_running_max():
    """accumulate 做“到目前为止的最大值”非常顺手。"""
    closes = [10.2, 10.8, 10.1, 11.5, 10.9, 12.3, 11.8]
    run_max = list(accumulate(closes, max))
    # 回撤 = 当前价相对历史最高价的跌幅
    drawdown = [round((c - m) / m * 100, 2) for c, m in zip(closes, run_max)]
    print('  收盘价  ', closes)
    print('  历史最高', run_max)
    print('  回撤%   ', drawdown)
    print('  最大回撤', min(drawdown), '%')


# ----------------------------------------------------------------- pairwise
def demo_pairwise():
    nums = [1, 4, 9, 16, 25]
    print('  pairwise      ', list(pairwise(nums)))
    print('  旧写法等价     ', list(zip(nums, nums[1:])))

    # 求相邻差
    diffs = [b - a for a, b in pairwise(nums)]
    print('  相邻差        ', diffs)

    # 求单调性
    trend = all(b >= a for a, b in pairwise(nums))
    print('  是否单调不减   ', trend)

    # 长文本判断有没有连续重复字符
    s = 'hello  wrold'
    dup = [(a, b) for a, b in pairwise(s) if a == b]
    print(f'  "{s}" 中的连续重复', dup)

    # 滑动窗口求平均，窗口 3
    vals = [10, 12, 11, 15, 14, 16, 20]
    win = [round(sum(w) / 3, 2) for w in zip(vals, vals[1:], vals[2:])]
    print('  3 日均值      ', win)


# -------------------------------------------------------------- zip / 补齐
def demo_zip_longest():
    names = ['张三', '李四', '王五', '赵六']
    scores = [90, 85, 78]
    print('  zip 截断         ', list(zip(names, scores)))
    print('  zip_longest 补齐  ',
          list(zip_longest(names, scores, fillvalue='缺考')))

    # 逐列合并多个不等长列表
    a, b, c = [1, 2, 3], [4, 5], [6]
    print('  三列合并         ', list(zip_longest(a, b, c, fillvalue=0)))


def demo_zip_strict():
    """3.10+ 的 strict=True：长度不等直接抛错，防止悄悄丢数据。"""
    try:
        list(zip([1, 2, 3], [4, 5], strict=True))
    except ValueError as e:
        print('  strict=True 抛错:', e)
    print('  正常长度一致     ', list(zip([1, 2], [3, 4], strict=True)))


def demo_zip_transpose():
    """zip(*matrix) 是转置矩阵的经典写法。"""
    matrix = [[1, 2, 3],
              [4, 5, 6],
              [7, 8, 9]]
    print('  原矩阵', matrix)
    print('  转置  ', [list(r) for r in zip(*matrix)])
    # 每行求和 = 对转置的每列求和
    print('  每行和', [sum(r) for r in matrix])
    print('  每列和', [sum(c) for c in zip(*matrix)])


# ----------------------------------------------------------------- compress
def demo_compress():
    data = ['a', 'b', 'c', 'd', 'e', 'f']
    mask = [1, 0, 1, 1, 0, 1]
    print('  data  ', data)
    print('  mask  ', mask)
    print('  compress', list(compress(data, mask)))

    # 本质等价于 itertools.compress(data, selectors)
    print('  等价写法', [d for d, m in zip(data, mask) if m])

    # 长度不足时 mask 决定上限，多出的 data 被丢弃
    print('  mask 更长', list(compress(['x', 'y'], [1, 0, 1, 1])))

    # 实用：过滤掉低于阈值的成绩，位置由条件生成
    scores = [55, 92, 68, 41, 88]
    passed = list(compress(scores, [s >= 60 for s in scores]))
    print('  及格成绩', passed)


# ------------------------------------------------------------ 综合小案例
def demo_case():
    """用 accumulate + pairwise 做一段完整的价格分析。"""
    closes = [100.0, 102.5, 99.8, 103.2, 105.0, 101.3, 106.7]

    print('  交易日       ', [f'T{i + 1}' for i in range(len(closes))])
    print('  收盘价       ', closes)

    # 单日涨跌
    day = [b - a for a, b in pairwise(closes)]

    # 累计收益率要按复利连乘：(1+r1)(1+r2)...-1
    # 若只是把单日收益率相加，会得到 -0.13% 这种“算术近似”，与真实
    # 累计涨幅 99.8/100-1 = -0.20% 不符，是常见算错的地方
    ratios = [b / a for a, b in pairwise(closes)]
    naive = list(accumulate([r - 1 for r in ratios], initial=0.0))[1:]
    compound = list(accumulate(ratios, operator.mul, initial=1.0))[1:]
    print('  累计涨跌%(算术)', [f'{r * 100:+.2f}' for r in naive])
    print('  累计涨跌%(复利)', [f'{(r - 1) * 100:+.2f}' for r in compound])
    print('  首日基准核对   ', f'{(closes[-1] / closes[0] - 1) * 100:+.2f}', '%')

    print('  单日涨跌     ', [f'{d:+.2f}' for d in day])

    # 连涨天数
    up = 0
    best = 0
    for d in day:
        up = up + 1 if d > 0 else 0
        best = max(best, up)
    print('  最长连涨     ', best, '天')


def main():
    print('=== 1. accumulate 基础 ===')
    demo_basic()
    print('=== 2. initial 参数 ===')
    demo_initial()
    print('=== 3. 历史最高与回撤 ===')
    demo_running_max()
    print('=== 4. pairwise 相邻处理 ===')
    demo_pairwise()
    print('=== 5. zip 与 zip_longest ===')
    demo_zip_longest()
    print('=== 6. zip(strict=True) ===')
    demo_zip_strict()
    print('=== 7. zip(*matrix) 转置 ===')
    demo_zip_transpose()
    print('=== 8. compress 筛选 ===')
    demo_compress()
    print('=== 9. 综合案例：收盘价分析 ===')
    demo_case()


if __name__ == '__main__':
    main()
