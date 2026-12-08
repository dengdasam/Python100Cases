# -*- coding: utf-8 -*-
"""186. statistics 统计函数

知识点：
  1. mean / fmean / harmonic_mean / geometric_mean 的区别
  2. median / median_low / median_high / median_grouped
  3. mode / multimode（3.8+，可能返回多个众数）
  4. variance / stdev 的样本（n-1）与总体（n）之分
  5. quantiles / linear_regression
  6. 何时该用 statistics，何时该用 numpy
"""

import statistics as st


# ------------------------------------------------------------------ 均值
def demo_means():
    data = [2, 4, 4, 4, 5, 5, 7, 9]
    print('  数据            ', data)
    print('  mean 算术平均    ', st.mean(data))
    print('  fmean（float 版）', st.fmean(data), '（3.8+，更快且不受大整数影响）')
    print('  median 中位数    ', st.median(data))
    print('  mode 众数        ', st.mode(data))

    # 调和平均 vs 几何平均：常用于比率、增长率
    rates = [60, 40]     # 去程 60km/h，回程 40km/h
    print('  往返速度 60 / 40')
    print('    算术平均       ', st.mean(rates), '（错！不等于全程平均速度）')
    print('    调和平均       ', st.harmonic_mean(rates), '（2ab/(a+b)，正确）')
    print('    验证 2d/(d/60+d/40)', 2 / (1 / 60 + 1 / 40))

    growth = [1.10, 1.08, 0.95]     # 三年的增长倍数
    print('  三年增长 1.10 1.08 0.95')
    print('    几何平均年化   ', round(st.geometric_mean(growth), 6))
    print('    三年累计       ', round(1.10 * 1.08 * 0.95, 6))
    print('    几何平均^3     ', round(st.geometric_mean(growth) ** 3, 6))


def demo_median():
    odd = [5, 3, 8, 1, 9]        # 排序后 [1, 3, 5, 8, 9]，正中是 5
    even = [9, 1, 5, 3, 7, 4]    # 排序后 [1, 3, 4, 5, 7, 9]
    print('  奇数个', odd, '排序后', sorted(odd))
    print('    median      ', st.median(odd))
    print('    median_low  ', st.median_low(odd))
    print('    median_high ', st.median_high(odd))
    print('  → 奇数个时三者完全相同，因为正中就是一个真实元素')

    print('  偶数个', even, '排序后', sorted(even))
    print('    median      ', st.median(even), '（中间两数 4 和 5 平均，得 4.5）')
    print('    median_low  ', st.median_low(even), '（取靠下的 4）')
    print('    median_high ', st.median_high(even), '（取靠上的 5）')

    # 这三个在什么场景下重要
    salaries = [8000, 9000, 10000, 11000]
    print('  薪资样本', salaries)
    print('    median      ', st.median(salaries),
          '（9500 元，现实中并不存在这个薪资）')
    print('    median_low  ', st.median_low(salaries),
          '元，是真实有人拿到的数')
    print('    median_high ', st.median_high(salaries),
          '元，同样是真实值')
    print('  → 对外公布薪资中位数时，给出真实存在的数更不容易被质疑')


def demo_mode():
    print('  单众数  ', st.mode([1, 2, 2, 3]))
    print('  多众数  ', st.multimode([1, 2, 2, 3, 3, 4]), '（3.8+）')
    print('  全不同  ', st.multimode([1, 2, 3]), '（返回全部，按首次出现顺序）')
    print('  单值时  ', st.mode(['a']), '（只有一个元素直接返回它）')

    # 众数在类别数据上的用法
    depts = ['技术', '技术', '销售', '技术', '运营', '销售', '技术']
    print('  部门', depts)
    print('  众数', st.mode(depts), '→ 人数最多的部门')


# ---------------------------------------------------------------- 离散度
def demo_dispersion():
    data = [2, 4, 4, 4, 5, 5, 7, 9]
    n = len(data)
    print('  数据', data, f'（n = {n}）')
    print('  极差 range       ', max(data) - min(data))
    print('  variance 样本     ', st.variance(data),
          '（除以 n-1，无偏估计，默认）')
    print('  pvariance 总体    ', st.pvariance(data), '（除以 n）')
    print('  stdev 样本        ', round(st.stdev(data), 6))
    print('  pstdev 总体       ', round(st.pstdev(data), 6))
    print('  手动校验 sample var',
          round(sum((x - st.mean(data)) ** 2 for x in data) / (n - 1), 6))
    print('  手动校验 population ',
          round(sum((x - st.mean(data)) ** 2 for x in data) / n, 6))

    # 变异系数：标准差 / 均值，用于比较不同量纲的波动
    a = [100, 102, 98, 101, 99]
    b = [10, 20, 0, 15, 5]
    print('  A', a, '→ 均值', st.mean(a), '标准差', round(st.stdev(a), 3),
          'CV', round(st.stdev(a) / st.mean(a), 4))
    print('  B', b, '→ 均值', st.mean(b), '标准差', round(st.stdev(b), 3),
          'CV', round(st.stdev(b) / st.mean(b), 4))
    print('  → 尽管 B 的绝对值大，但 A 的波动相对更小')


def demo_quantiles():
    data = [2, 4, 4, 4, 5, 5, 7, 9]
    print('  数据', data)
    print('  quantiles(n=4)   ', st.quantiles(data, n=4), '（四分位，3.8+）')
    print('  quantiles(n=10)  ', st.quantiles(data, n=10), '（十分位）')
    # inclusive 方法：把首尾也算作分位点
    print('  inclusive 版      ', st.quantiles(data, n=4, method='inclusive'))
    print('  → 默认 exclusive，与 numpy 的 linear 插值法不同，跨库对比要留意')


def demo_regression():
    """linear_regression：最小二乘拟合 y = slope * x + intercept。"""
    x = [1, 2, 3, 4, 5, 6]
    y = [2.1, 4.2, 5.8, 8.1, 10.2, 11.9]
    slope, intercept = st.linear_regression(x, y)
    print('  x', x)
    print('  y', y)
    print(f'  拟合 y = {slope:.4f}x + {intercept:.4f}')

    # 相关系数 R²
    y_mean = st.mean(y)
    ss_tot = sum((v - y_mean) ** 2 for v in y)
    ss_res = sum((v - (slope * k + intercept)) ** 2 for k, v in zip(x, y))
    r2 = 1 - ss_res / ss_tot
    print(f'  R² = {r2:.6f}')
    print('  预测 x=7 →', round(slope * 7 + intercept, 4))
    print('  correlation 直接算', round(st.correlation(x, y), 6))


def demo_real_case():
    """综合：一份考试成绩的完整统计报告。"""
    scores = [92, 85, 78, 88, 95, 61, 72, 88, 90, 55, 79, 84, 88, 66, 93]
    scores_sorted = sorted(scores)
    print('  成绩（升序）', scores_sorted)
    print(f'  人数 {len(scores)}  '
          f'最高 {max(scores)}  最低 {min(scores)}  极差 {max(scores) - min(scores)}')
    print(f'  平均 {st.mean(scores):.2f}  '
          f'中位 {st.median(scores):.1f}  '
          f'众数 {st.mode(scores)}')
    print(f'  标准差 {st.stdev(scores):.2f}  '
          f'标准误 {st.stdev(scores) / len(scores) ** 0.5:.2f}')
    q1, q2, q3 = st.quantiles(scores, n=4)
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    print(f'  Q1 {q1:.1f}  Q2 {q2:.1f}  Q3 {q3:.1f}  IQR {iqr:.1f}')
    print(f'  异常值判定范围 [{lo:.1f}, {hi:.1f}]')
    print('  异常值', [s for s in scores if s < lo or s > hi], '（Tukey 法）')

    # 分档统计
    bins = [(90, 101, '优'), (80, 90, '良'), (70, 80, '中'),
            (60, 70, '及格'), (0, 60, '不及格')]
    print('  分档：')
    for lo_, hi_, name in bins:
        cnt = sum(1 for s in scores if lo_ <= s < hi_)
        print(f'    {name:<4} [{lo_:>2}, {hi_:>3})  {cnt:>2} 人  '
              f'{cnt / len(scores) * 100:>5.1f}%')


def main():
    print('=== 1. 四种均值 ===')
    demo_means()
    print('=== 2. 中位数的三种取法 ===')
    demo_median()
    print('=== 3. 众数与多众数 ===')
    demo_mode()
    print('=== 4. 方差与标准差 ===')
    demo_dispersion()
    print('=== 5. 分位数 ===')
    demo_quantiles()
    print('=== 6. 线性回归与相关系数 ===')
    demo_regression()
    print('=== 7. 综合案例：成绩统计报告 ===')
    demo_real_case()


if __name__ == '__main__':
    main()
