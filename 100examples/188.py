# -*- coding: utf-8 -*-
"""188. fractions 分数

知识点：
  1. Fraction 会自动约分，1/3 + 1/6 精确得 1/2
  2. 用 Fraction 算连分数逼近 π，理解浮点与精确值的差距
  3. limit_denominator 找“最接近的简单分数”
  4. 斐波那契与黄金比率的分数逼近
  5. Fraction 与 Decimal、int、float 的互转
  6. 用 Fraction 计算概率，避免 1/3 + 1/3 + 1/3 差一点点
"""

from fractions import Fraction
import math


def demo_basic():
    a = Fraction(1, 3)
    b = Fraction(1, 6)
    print('  Fraction(1, 3)  =', a)
    print('  Fraction(1, 6)  =', b)
    print('  a + b           =', a + b, '（自动约分成 1/2）')
    print('  a - b           =', a - b)
    print('  a * b           =', a * b)
    print('  a / b           =', a / b)

    # 构造方式
    print('  从字符串构造     ', Fraction('0.25'), '=', Fraction('1/4') if False else Fraction('1/4'))
    print('  从 float 构造    ', Fraction(0.5), '（0.5 能被二进制精确表示）')
    print('  从 float 构造 0.1', Fraction(0.1),
          '← 得到的是浮点真实存储值，不是 1/10')
    print('  正确写法         ', Fraction(1, 10), '或 Fraction("0.1") =',
          Fraction('0.1'))

    # 属性
    f = Fraction(-6, 8)
    print('  Fraction(-6, 8) =', f, ' 分子', f.numerator, ' 分母', f.denominator,
          '（符号统一放在分子上）')
    print('  Fraction(10, 5) =', Fraction(10, 5), '（能整除就化成整数）')


def demo_float_compare():
    """同一个表达式，float 与 Fraction 的结果差异。"""
    # 1) 0.1 累加 10 次：float 必错，Fraction 必对
    f_acc = Fraction(0)
    for _ in range(10):
        f_acc += Fraction(1, 10)
    fl_acc = 0.0
    for _ in range(10):
        fl_acc += 0.1
    print('  0.1 累加 10 次')
    print('    Fraction =', f_acc, ' == 1 ?', f_acc == 1)
    print('    float    =', repr(fl_acc), ' == 1 ?', fl_acc == 1)

    # 2) 三分之一的三倍
    f3 = Fraction(1, 3) * 3
    fl3 = (1 / 3) * 3
    print('  (1/3) * 3')
    print('    Fraction =', f3, ' == 1 ?', f3 == 1)
    print('    float    =', repr(fl3), ' == 1 ?', fl3 == 1,
          '← 这里 float 恰好凑回 1.0，是侥幸')

    # 3) 分母互质的分数求和：float 会在末位产生偏差
    terms = [Fraction(1, k) for k in [3, 7, 11, 13, 17, 19]]
    f_sum = sum(terms)
    fl_sum = sum(float(t) for t in terms)
    print('  1/3 + 1/7 + 1/11 + 1/13 + 1/17 + 1/19')
    print('    Fraction =', f_sum)
    print('    float    =', repr(fl_sum))
    print('    把精确值转 float 再比:', float(f_sum) == fl_sum,
          '← 这一次两者恰好相同，说明 float 误差在本例可忽略')

    # 4) 关键：直接拿 float 结果和 Fraction 比
    #    Python 会把 Fraction 精确提升来做比较，于是“看起来相等”的
    #    两个数被判为不等 —— 这才是业务代码里真正会翻车的地方
    print('    fl_sum == f_sum ?', fl_sum == f_sum,
          '← False！float 的 0.7554777523817772 与精确分数不相等')
    print('    → 计税、分摊这类场景必须全程用 Fraction/Decimal，')
    print('      不能中途换成 float 再做比较')


def demo_pi():
    """用莱布尼茨级数 + Fraction 算 π 的有理逼近。"""
    # π/4 = 1 - 1/3 + 1/5 - 1/7 + ...
    def leibniz(n_terms):
        s = Fraction(0)
        for i in range(n_terms):
            s += Fraction(1, 2 * i + 1) * (-1) ** i
        return s * 4

    print('  莱布尼茨级数逼近 π：')
    print('    项数      浮点近似      误差        分数分子位数')
    for n in [1, 10, 100, 1000, 2000]:
        v = leibniz(n)
        # 只输出位数，不转字符串，避免遇到 4300 位上限
        ndig = len(str(v.numerator))
        print(f'    {n:>5}    {float(v):.10f}  '
              f'{abs(float(v) - math.pi):.3e}      {ndig:>5} 位')

    print(f'  真实 π       {math.pi:.10f}')
    print('  → 分数会越算越“胖”：分母是奇数的连乘，位数近似线性增长，')
    print('    这也是 Fraction 不适合大规模数值计算的直接原因（每一项都要求 GCD）')

    # 用 limit_denominator 求简单分数逼近
    print('  π 的简单分数逼近：')
    for lim in [10, 100, 1000]:
        pi_f = Fraction(math.pi).limit_denominator(lim)
        print(f'    limit_denominator({lim:<5}) = {str(pi_f):<10} '
              f'≈ {float(pi_f):.10f}  误差 {abs(float(pi_f) - math.pi):.2e}')
    print('  著名的 355/113：', Fraction(355, 113),
          f'≈ {355 / 113:.10f}  误差 {abs(355 / 113 - math.pi):.2e}')
    print('  → 355/113 至今是工程上最好用的 π 近似分数（祖冲之的密率）')


def demo_golden():
    """斐波那契相邻项之比 → 黄金比率，用 Fraction 看得见收敛过程。"""
    a, b = 1, 1
    print('  F(n+1)/F(n) 的收敛（每项都列，观察交替逼近）：')
    for i in range(1, 13):
        a, b = b, a + b
        f = Fraction(b, a)
        print(f'    F{b:>3}/F{a:<3} = {str(f):<10} ≈ {float(f):.10f}')
    phi = (1 + 5 ** 0.5) / 2
    print(f'  黄金比率 (1+√5)/2 = {phi:.10f}')
    print('  → 比值在 φ 两侧交替振荡，分母是相邻斐波那契数')
    print('  最接近黄金比率的简单分数 89/55 =',
          Fraction(89, 55), f'≈ {89 / 55:.10f}')
    # 用 limit_denominator 自动找
    print('  limit_denominator(200) =', Fraction(phi).limit_denominator(200))


def demo_limit_denominator():
    """limit_denominator 在工程上的用法：把小数还原成人能读的分数。"""
    cases = [0.14285714285714285, 0.3333333333333333, 1.5, 0.1, 0.6180339887]
    print('  小数 → 简单分数（分母上限 100）')
    for x in cases:
        # 先还原 float 的精确分数，再限制分母
        exact = Fraction(x)
        simple = exact.limit_denominator(100)
        print(f'    {x:<22} 简化后 {str(simple):<8} '
              f'（精确值分母有 {len(str(exact.denominator))} 位）')

    # 注意：直接从 float 转，会得到冗长但精确的分数
    print('  Fraction(0.1) 不加限制 =', Fraction(0.1))
    print('  → 这个分数的分母是 2 的幂，正好说明 float 用二进制存储')


def demo_money_split():
    """按比例分配金额：用 Fraction 保证不丢分。"""
    total_cents = 10000     # 100.00 元，单位：分
    shares = [Fraction(1, 3), Fraction(1, 3), Fraction(1, 6), Fraction(1, 6)]
    print('  总额', total_cents / 100, '元')
    print('  比例', [str(s) for s in shares], '合计', sum(shares))

    parts = []
    acc = 0
    for s in shares[:-1]:
        c = int(total_cents * s)        # 向下取整
        parts.append(c)
        acc += c
    parts.append(total_cents - acc)     # 最后一笔吃掉尾差
    print('  分配（分）', parts, '合计', sum(parts))

    # 用 float 直接乘会得到浮点误差
    fp = [total_cents * float(s) for s in shares]
    print('  float 直接乘', fp)
    print('  int 后合计  ', sum(int(x) for x in fp),
          '← 少分了', total_cents - sum(int(x) for x in fp), '分')


def demo_probability():
    """概率计算：掷两枚骰子点数和为 7 的概率。"""
    outcomes = {}
    for a in range(1, 7):
        for b in range(1, 7):
            outcomes[a + b] = outcomes.get(a + b, 0) + 1
    total = 36
    print('  两枚骰子点数和分布：')
    for k in sorted(outcomes):
        p = Fraction(outcomes[k], total)
        bar = '#' * outcomes[k]
        print(f'    {k:>2}  {outcomes[k]:>2}/{total} = {str(p):<5} {p * 100:>6.2f}%  {bar}')

    p7 = Fraction(outcomes[7], total)
    print('  和为 7 的概率 =', p7, f'= {float(p7):.6f}')
    print('  用 float 校验   =', 6 / 36, '  相等?', p7 == Fraction(6, 36))

    # 三个不同点数和为 7 的概率
    cnt = sum(1 for a in range(1, 7) for b in range(1, 7) for c in range(1, 7)
              if a + b + c == 7)
    p = Fraction(cnt, 216)
    print(f'  三枚骰子和为 7： {cnt}/216 = {p} ≈ {float(p):.6f}')


def demo_convert():
    from decimal import Decimal
    f = Fraction(3, 8)
    print('  Fraction(3, 8)')
    print('    → float   ', float(f))
    print('    → Decimal ', Decimal(f.numerator) / Decimal(f.denominator))
    print('    → 字符串   ', str(f))
    print('    → 带分数   ', f'{f.numerator // f.denominator} '
                          f'{f.numerator % f.denominator}/{f.denominator}'
          if f.numerator > f.denominator else '（真分数，无整数部分）')

    # 带分数计算
    mixed = Fraction(17, 5)
    whole = mixed.numerator // mixed.denominator
    rest = mixed.numerator % mixed.denominator
    print(f'  Fraction(17, 5) = {mixed} = {whole} 又 {rest}/{mixed.denominator}')
    print('  转百分数         ', f'{float(mixed) * 100:.1f}%')


def main():
    print('=== 1. 基本运算与自动约分 ===')
    demo_basic()
    print('=== 2. Fraction vs float 精度对比 ===')
    demo_float_compare()
    print('=== 3. 用分数逼近 π ===')
    demo_pi()
    print('=== 4. 黄金比率与斐波那契 ===')
    demo_golden()
    print('=== 5. limit_denominator 还原简单分数 ===')
    demo_limit_denominator()
    print('=== 6. 按比例分钱不丢分 ===')
    demo_money_split()
    print('=== 7. 概率计算 ===')
    demo_probability()
    print('=== 8. 类型互转 ===')
    demo_convert()


if __name__ == '__main__':
    main()
