# -*- coding: utf-8 -*-
"""185. math 常用函数

知识点：
  1. gcd / lcm（3.9+）/ 多个参数一起求
  2. isqrt：整数平方根，避免 float 精度丢失
  3. comb / perm / factorial：组合、排列、阶乘
  4. dist / hypot / prod 等高阶函数
  5. 浮点的边界：inf / nan / isclose / copysign
  6. ceil / floor / trunc 与 round 的区别（round 是银行家舍入）
"""

import math


# ---------------------------------------------------------------- 数论
def demo_gcd_lcm():
    print('  gcd(12, 18)      ', math.gcd(12, 18))
    print('  gcd(12, 18, 24)  ', math.gcd(12, 18, 24), '（3.9+ 支持多参数）')
    print('  gcd() 空参数      ', math.gcd(), '（返回 0，是加法单位元）')
    print('  lcm(4, 6)        ', math.lcm(4, 6))
    print('  lcm(2, 3, 4)     ', math.lcm(2, 3, 4))

    # 通分：1/4 + 1/6 的分母 = lcm(4,6) = 12
    d = math.lcm(4, 6)
    n = d // 4 + d // 6
    print(f'  1/4 + 1/6 = {n}/{d} ≈ {n / d:.4f}')
    print('  分数模块验证  ', __import__('fractions').Fraction(1, 4) +
          __import__('fractions').Fraction(1, 6))


def demo_isqrt():
    """isqrt 返回整数平方根（向下取整），大数也不丢精度。"""
    for n in [0, 1, 15, 16, 17, 100]:
        print(f'    isqrt({n:>4}) = {math.isqrt(n):<3} '
              f'判断完全平方数: {math.isqrt(n) ** 2 == n}')

    # 浮点 sqrt 在大数上会错
    big = 10 ** 40 + 1
    print('  big = 10**40 + 1')
    print('    float sqrt 的平方是否等于 big:',
          math.sqrt(big) ** 2 == big, '（float 只有 53 位有效位）')
    r = math.isqrt(big)
    print('    isqrt =', r)
    print('    isqrt**2 == big:', r ** 2 == big, '  (r+1)**2 > big:', (r + 1) ** 2 > big)
    print('  → 判断大数是否完全平方数必须用 isqrt')


def demo_comb_perm():
    print('  factorial(5)      ', math.factorial(5))
    print('  perm(5, 2) = 5!/(5-2)! ', math.perm(5, 2))
    print('  comb(5, 2) = 5!/(2!3!) ', math.comb(5, 2))
    print('  comb(5, 2, 3) 多组求和  ', math.comb(5, 2) + math.comb(5, 3))

    # 从 10 人里选 3 人组队，再排顺序
    print('  10 选 3 组合数      ', math.comb(10, 3))
    print('  10 选 3 排列数      ', math.perm(10, 3))
    print('  校验 perm = comb * 3!',
          math.perm(10, 3) == math.comb(10, 3) * math.factorial(3))

    # 二项式展开系数
    n = 5
    coef = [math.comb(n, k) for k in range(n + 1)]
    print('  (a+b)^5 的系数       ', coef)
    print('  系数和 = 2^5        ', sum(coef), '=', 2 ** n)


# -------------------------------------------------------------- 数值工具
def demo_dist_prod():
    print('  dist((0,0),(3,4))     ', math.dist((0, 0), (3, 4)))
    print('  hypot(3, 4)           ', math.hypot(3, 4))
    print('  hypot(3, 4, 12)       ', math.hypot(3, 4, 12), '（3.8+ 支持多维）')
    print('  prod([1,2,3,4])       ', math.prod([1, 2, 3, 4]))
    print('  prod([1,2,3], start=10)', math.prod([1, 2, 3], start=10))

    # 几何：三角形面积（海伦公式）
    a, b, c = 3.0, 4.0, 5.0
    s = (a + b + c) / 2
    area = math.sqrt(s * (s - a) * (s - b) * (s - c))
    print(f'  边长 {a} {b} {c} 的三角形面积', area)

    # 两点距离的批量计算
    pts = [(0, 0), (3, 4), (6, 8)]
    print('  相邻点距离', [round(math.dist(pts[i], pts[i + 1]), 3)
                       for i in range(len(pts) - 1)])


# --------------------------------------------------------- 取整与舍入
def demo_rounding():
    vals = [2.5, 3.5, -2.5, 2.4, 2.6, 7.5]
    print('  值      round  floor  ceil  trunc')
    for v in vals:
        print(f'  {v:>5}  {round(v):>5}  {math.floor(v):>5}  '
              f'{math.ceil(v):>4}  {math.trunc(v):>5}')
    print('  注意 round(2.5) = 2，round(3.5) = 4 —— 银行家舍入（四舍六入五取偶）')
    print('        floor 永远是“向下”，ceil 永远是“向上”，与正负号无关的方向是数轴方向')

    # 保留小数位也有同样的坑
    print('  round(2.675, 2) =', round(2.675, 2), '（2.675 实际存的是 2.67499...）')
    print('  round(1.005, 2) =', round(1.005, 2))


def demo_float_edge():
    inf, nan = math.inf, math.nan
    print('  inf            ', inf)
    print('  -inf           ', -inf)
    print('  inf > 10**308  ', inf > 10 ** 308)
    print('  isinf / isfinite', math.isinf(inf), math.isfinite(1.0))
    print('  isnan          ', math.isnan(nan))
    print('  nan == nan     ', nan == nan, '（永远为 False！）')
    print('  nan 应用 is 判断', nan is math.nan)
    print('  inf - inf      ', inf - inf, '（得到 nan）')

    # isclose：浮点比较的正确姿势
    a, b = 0.1 + 0.2, 0.3
    print('  0.1+0.2 == 0.3     ', a == b)
    print('  实际差值           ', f'{a - b:.4e}')
    print('  相对误差           ', f'{abs(a - b) / b:.4e}')
    print('  isclose 默认        ', math.isclose(a, b),
          '（默认 rel_tol=1e-9）')
    print('  isclose rel_tol=1e-17', math.isclose(a, b, rel_tol=1e-17),
          '（阈值比误差还小，判为不等）')
    print('  isclose abs_tol=1e-16', math.isclose(a, b, rel_tol=0,
                                              abs_tol=1e-16))

    # copysign / fabs
    print('  copysign(3, -1)    ', math.copysign(3, -1))
    print('  fabs(-3.5)         ', math.fabs(-3.5))


def main():
    print('=== 1. gcd 与 lcm ===')
    demo_gcd_lcm()
    print('=== 2. isqrt 整数平方根 ===')
    demo_isqrt()
    print('=== 3. 阶乘 / 排列 / 组合 ===')
    demo_comb_perm()
    print('=== 4. dist / hypot / prod ===')
    demo_dist_prod()
    print('=== 5. 四种取整方式对比 ===')
    demo_rounding()
    print('=== 6. 浮点边界：inf / nan / isclose ===')
    demo_float_edge()


if __name__ == '__main__':
    main()
