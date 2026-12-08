# -*- coding: utf-8 -*-
"""187. decimal 精确计算

知识点：
  1. 为什么 0.1 + 0.2 != 0.3：二进制浮点无法精确表示十进制小数
  2. Decimal 用十进制存储，能精确表示 0.1
  3. 用字符串构造 Decimal，绝不要用 float 构造
  4. 舍入模式：ROUND_HALF_UP（我们习惯的四舍五入）vs 默认的 ROUND_HALF_EVEN
  5. quantize 保留小数位，context 设精度
  6. 金额、税率、利息等场景必须用 Decimal
"""

from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN, getcontext
from decimal import ROUND_DOWN, ROUND_UP, localcontext


# ------------------------------------------------------------ 浮点问题
def demo_why():
    print('  浮点直接算：')
    print('    0.1 + 0.2      =', repr(0.1 + 0.2))
    print('    是否等于 0.3    ', 0.1 + 0.2 == 0.3)

    print('  典型的金额错误：')
    total = 0.0
    for _ in range(10):
        total += 0.1
    print(f'    累加 10 次 0.1  = {total!r}')
    print(f'    是否等于 1.0    {total == 1.0}')

    print('  浮点的真实存储值：')
    print('    0.1 实际是      ', Decimal(0.1), '（用 float 构造，污染被带进来）')
    print('    0.1 精确表达    ', Decimal('0.1'), '（用字符串构造，干净）')
    print('    → 这一条是最常犯的错：Decimal(0.1) 一点用都没有')


def demo_basic():
    a = Decimal('0.1')
    b = Decimal('0.2')
    print('  a =', a, ' b =', b)
    print('  a + b           =', a + b)
    print('  a + b == 0.3    =', a + b == Decimal('0.3'))
    print('  a * 3           =', a * 3)
    print('  1 - a           =', Decimal('1') - a)

    # 用字符串构造
    print('  Decimal("1.10") 的值    ', Decimal('1.10'))
    print('  Decimal("1.10") 的位数  ', Decimal('1.10').as_tuple())
    print('  Decimal("1.10") == 1.1   ', Decimal('1.10') == Decimal('1.1'),
          '（数值相等，但精度表示不同）')

    # 从其他类型构造
    print('  Decimal(10)     =', Decimal(10))
    print('  Decimal("1e3")  =', Decimal('1e3'))
    print('  Decimal("-0")   =', Decimal('-0'))


# ------------------------------------------------------------- 舍入模式
def demo_rounding():
    """同一个数，不同舍入模式给出不同结果。"""
    vals = ['0.5', '1.5', '2.5', '3.5', '-0.5', '-1.5', '2.675', '1.005']
    modes = [
        ('ROUND_HALF_UP', ROUND_HALF_UP, '四舍五入（我们习惯的，0.5 进位）'),
        ('ROUND_HALF_EVEN', ROUND_HALF_EVEN, '银行家舍入（0.5 取偶，Python 默认）'),
        ('ROUND_DOWN', ROUND_DOWN, '向零截断'),
        ('ROUND_UP', ROUND_UP, '向远离零的方向进位'),
    ]
    print('  取值'.ljust(10), '  '.join(f'{m[0][6:]:>9}' for m in modes))
    for v in vals:
        d = Decimal(v)
        row = [str(d.quantize(Decimal('1'), rounding=m[1])) for m in modes]
        print(f'  {v:>8}  ', '  '.join(f'{x:>13}' for x in row))

    print('  说明：')
    for name, _, desc in modes:
        print(f'    {name:<16} {desc}')

    # 保留两位小数的经典坑
    print('  保留两位小数：')
    for v in ['2.675', '1.005', '0.125', '1.115']:
        up = Decimal(v).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        ev = Decimal(v).quantize(Decimal('0.01'), rounding=ROUND_HALF_EVEN)
        print(f'    {v:<6} HALF_UP → {up}   HALF_EVEN → {ev}')


def demo_quantize():
    d = Decimal('3.14159265')
    print('  原值', d)
    for exp, label in [('1', '整数'), ('0.1', '1 位'), ('0.01', '2 位'),
                       ('0.001', '3 位')]:
        print(f'    保留{label:<4} quantize({exp:<6}) = '
              f'{d.quantize(Decimal(exp), rounding=ROUND_HALF_UP)}')

    # 金额展示必须带固定的两位，包括整数
    price = Decimal('19')
    print('  金额格式化：')
    print('    Decimal("19") → ', price.quantize(Decimal('0.01')),
          '（补齐成 19.00）')
    print('    直接 print   → ', price, '（原样 19）')

    # 单位换算：分 → 元
    cents = Decimal('1999')
    print('  1999 分 =', (cents / 100).quantize(Decimal('0.01')), '元')


# ---------------------------------------------------------------- 精度
def demo_context():
    print('  默认精度（28 位有效数字）：')
    print('    1/3 =', Decimal(1) / Decimal(3))
    print('    getcontext().prec =', getcontext().prec)

    with localcontext() as ctx:
        ctx.prec = 10
        print('    改为 10 位后 1/3 =', Decimal(1) / Decimal(3))
        ctx.prec = 50
        print('    改为 50 位后 1/3 =', Decimal(1) / Decimal(3))

    # 注意：localcontext 退出后恢复原精度
    print('    退出后 prec 恢复 =', getcontext().prec)

    # 注意：context 精度对整数同样生效！这是极易踩的坑
    big = Decimal(2) ** 100
    exact = 1267650600228229401496703205376
    print('  2^100 =', big)
    print('    是否精确       ', big == exact, '← 默认 28 位精度装不下 31 位数字')
    with localcontext() as ctx:
        ctx.prec = 40
        big2 = Decimal(2) ** 100
        print('    prec=40 后     ', big2, ' 精确:', big2 == exact)
    print('  → Decimal 不是“无限精度”，整数运算也会被 context.prec 截断')


# --------------------------------------------------------- 实际业务
def demo_money():
    """金额运算：税费、折扣、分摊。"""
    price = Decimal('99.99')
    qty = 3
    rate = Decimal('0.13')

    subtotal = (price * qty).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    tax = (subtotal * rate).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    total = subtotal + tax
    print('  单价      ', price)
    print('  数量      ', qty)
    print('  小计      ', subtotal)
    print('  税率      ', rate)
    print('  税额      ', tax)
    print('  应付总额   ', total)

    # 如果用 float
    f_sub = 99.99 * 3
    f_tax = f_sub * 0.13
    print('  float 算出来：', f'{f_sub + f_tax:.10f}', '← 有尾数污染')

    # 分摊：把 100 元按三人均分，必须保证加起来还是 100
    total_amt = Decimal('100.00')
    n = 3
    each = (total_amt / n).quantize(Decimal('0.01'), rounding=ROUND_DOWN)
    parts = [each] * (n - 1)
    parts.append(total_amt - sum(parts))    # 最后一笔吃尾差
    print('  100 元分给 3 人：', parts, '合计', sum(parts))

    # 利息：复利计算
    principal = Decimal('10000')
    annual = Decimal('0.035')
    years = 10
    final = (principal * (1 + annual) ** years).quantize(
        Decimal('0.01'), rounding=ROUND_HALF_UP)
    print(f'  1 万元 {annual * 100}% 复利 {years} 年 → {final} 元')
    print(f'    利息 {final - principal} 元')
    print(f'    单利对照 {(principal * (1 + annual * years)).quantize(Decimal("0.01"))} 元')


def demo_compare():
    """Decimal 与 float、Fraction 的比较。"""
    from fractions import Fraction
    x = Decimal('0.1')
    print('  Decimal("0.1") == 0.1        ', x == 0.1,
          '（False：float 的 0.1 不是精确的 0.1）')
    print('  Decimal("0.1") == Fraction(1,10)',
          x == Fraction(1, 10), '（True：都是精确值）')
    print('  Decimal("0.5") == 0.5        ', Decimal('0.5') == 0.5,
          '（True：0.5 二进制能精确表示）')
    print('  → 与 float 混算会自动转成 float，务必全程用 Decimal')

    # 排序 / 比较
    vals = [Decimal('1.10'), Decimal('1.1'), Decimal('1.05')]
    print('  排序', sorted(vals))
    print('  sum ', sum(vals))
    print('  注意 1.10 与 1.1 数值相等，排序时保持稳定（原顺序不变），')
    print('       但它们的精度表示不同，用于展示时可以体现“1.10 元”')
    print('  去重看数值   ', len(set(vals)), '个不同值 out of', len(vals))


def main():
    print('=== 1. 为什么需要 Decimal ===')
    demo_why()
    print('=== 2. 基本构造与运算 ===')
    demo_basic()
    print('=== 3. 四种舍入模式 ===')
    demo_rounding()
    print('=== 4. quantize 控制小数位 ===')
    demo_quantize()
    print('=== 5. 上下文精度 ===')
    demo_context()
    print('=== 6. 业务场景：金额与利息 ===')
    demo_money()
    print('=== 7. Decimal / float / Fraction 比较 ===')
    demo_compare()


if __name__ == '__main__':
    main()
