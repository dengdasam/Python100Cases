# -*- coding: utf-8 -*-
"""189. random 可复现随机

知识点：
  1. seed 让结果可复现（测试、论文实验必须）
  2. 局部 Random 实例 vs 全局 random 的区别
  3. choices（可重复、带权重）vs sample（不重复）
  4. shuffle 原地打乱 vs 用 sample 做非破坏性洗牌
  5. random 不是密码学安全！敏感场景用 secrets
  6. 加权抽样的三种写法与常见坑
"""

import random
import secrets
import string


# -------------------------------------------------------------- seed
def demo_seed():
    random.seed(42)
    a = [random.random() for _ in range(3)]
    random.seed(42)
    b = [random.random() for _ in range(3)]
    print('  seed(42) 生成三次：', [f'{x:.6f}' for x in a])
    print('  再 seed(42) 三次：', [f'{x:.6f}' for x in b])
    print('  完全一致         ', a == b)

    random.seed(43)
    c = [random.random() for _ in range(3)]
    print('  seed(43) 三次：  ', [f'{x:.6f}' for x in c], '← 换了种子全变')

    # 局部实例：不污染全局状态
    r1 = random.Random(100)
    r2 = random.Random(100)
    print('  独立 Random(100) 一致:', [r1.randint(1, 10) for _ in range(3)] ==
          [r2.randint(1, 10) for _ in range(3)])

    # 用字符串做种子
    r3 = random.Random('my-experiment-v1')
    print('  字符串种子同样可复现:', r3.randint(0, 1000))


# ------------------------------------------------------------- 基本函数
def demo_basic():
    random.seed(2024)
    print('  random()        ', f'{random.random():.6f}', '（[0, 1) 浮点）')
    print('  uniform(1, 10)  ', f'{random.uniform(1, 10):.4f}')
    print('  randint(1, 6)   ', random.randint(1, 6), '（闭区间 [1, 6]）')
    print('  randrange(1, 6) ', random.randrange(1, 6), '（半开区间 [1, 6)）')
    print('  randrange(0, 100, 10)', random.randrange(0, 100, 10), '（步长 10）')
    print('  getrandbits(8)  ', random.getrandbits(8), '（0~255 的随机整数）')

    # 掷骰子验证均匀性
    counts = {i: 0 for i in range(1, 7)}
    for _ in range(60000):
        counts[random.randint(1, 6)] += 1
    print('  6 万次掷骰子分布（理想各 10000）：')
    for k in range(1, 7):
        print(f'    {k}: {counts[k]:>5}  '
              f'{"#" * (counts[k] // 500)}')


# ------------------------------------------------------ choices / sample
def demo_choices_sample():
    random.seed(7)
    pool = list('abcdef')

    print('  choices 有放回（可能重复）：')
    print('    ', random.choices(pool, k=6))
    print('  sample 无放回（不重复）：')
    print('    ', random.sample(pool, k=6))
    print('  池子', pool)

    print('  sample 取超过长度会报错：')
    try:
        random.sample(pool, k=10)
    except ValueError as e:
        print('   ', e)
    print('  choices 取超过长度没问题：', random.choices(pool, k=10))

    # shuffle 原地 vs sample 新建
    deck = list(range(1, 8))
    print('  原始牌组     ', deck)
    copy_deck = deck[:]
    random.shuffle(copy_deck)
    print('  shuffle 之后  ', copy_deck, '（原对象被改）')
    print('  原 deck 仍是  ', deck,
          '← 我 copy 了一份才改的' if deck != copy_deck else '')
    shuffled = random.sample(deck, k=len(deck))
    print('  sample 洗牌   ', shuffled, '（原对象不变）')

    # 从头做一次破坏性洗牌演示
    d2 = list(range(1, 8))
    random.shuffle(d2)
    print('  直接 shuffle  ', d2, '← 注意变量本身已经变了')


def demo_weighted():
    """三种加权抽样写法。"""
    random.seed(11)
    items = ['A', 'B', 'C']
    weights = [1, 2, 7]

    # 方法 1：random.choices 带 weights（最推荐）
    res = random.choices(items, weights=weights, k=10)
    print('  choices(weights=)', res)

    # 方法 2：用 cum_weights 更快（避免每次算前缀和）
    cum = [1, 3, 10]
    res2 = random.choices(items, cum_weights=cum, k=10)
    print('  choices(cum_weights=)', res2)

    # 方法 3：手动实现（等价，但可控）
    def manual(n):
        cum_w = []
        s = 0
        for w in weights:
            s += w
            cum_w.append(s)
        out = []
        for _ in range(n):
            x = random.random() * s
            for i, c in enumerate(cum_w):
                if x < c:
                    out.append(items[i])
                    break
        return out
    print('  手动实现        ', manual(10))

    # 验证分布
    random.seed(12)
    big = random.choices(items, weights=weights, k=10000)
    print('  1 万次分布（期望 10% / 20% / 70%）：')
    for it, w in zip(items, weights):
        n = big.count(it)
        print(f'    {it}: {n:>5}  {n / 100:.1f}%')


# ----------------------------------------------------------- 实用模式
def demo_patterns():
    random.seed(99)

    # 随机字符串（非安全场景）
    chars = string.ascii_letters + string.digits
    pwd = ''.join(random.choices(chars, k=12))
    print('  随机串（random）  ', pwd, f'（长度 {len(pwd)}）')

    # 抽奖：抽 3 个不同的人
    people = ['张三', '李四', '王五', '赵六', '钱七', '孙八', '周九']
    print('  抽 3 人获奖      ', random.sample(people, 3))
    print('  抽 1 人          ', random.choice(people))

    # 按比例分组（打乱后切片，保证组大小均衡）
    students = [f'学生{i:02d}' for i in range(1, 21)]
    random.shuffle(students)
    groups = [students[i::5] for i in range(5)]
    print('  20 人分 5 组（每组 4 人）：')
    for i, g in enumerate(groups, 1):
        print(f'    第{i}组', g)

    # 生成测试数据
    rows = [(random.randint(18, 60), random.choice(['男', '女']),
             round(random.uniform(1.55, 1.90), 2)) for _ in range(5)]
    print('  模拟数据 (年龄, 性别, 身高):')
    for r in rows:
        print('   ', r)


# --------------------------------------------------------- 安全随机
def demo_secret():
    """random 用的是 Mersenne Twister，可被预测，不能用于密码。"""
    print('  secrets.token_hex(8)      ', secrets.token_hex(8))
    print('  secrets.token_urlsafe(12) ', secrets.token_urlsafe(12))
    print('  secrets.randbelow(100)    ', secrets.randbelow(100))
    print('  secrets.choice("abcde")   ', secrets.choice('abcde'))
    print('  secrets.randbits(32)      ', secrets.randbits(32))

    # 生成一次性的验证码（6 位数字，允许前导 0）
    code = ''.join(secrets.choice(string.digits) for _ in range(6))
    print('  6 位验证码                ', code)

    # 生成 API Key 风格串（前缀 + 随机）
    key = 'sk_' + secrets.token_urlsafe(24)
    print('  API Key 形式              ', key[:20] + '...')
    print('  长度', len(key))

    print('  对比：random 的种子是时间，攻击者知道大致时间就能穷举；')
    print('        secrets 用操作系统熵源（/dev/urandom），无法预测。')


def demo_compare_secret():
    """演示 random 的可预测性：知道种子就能完整复现序列。"""
    print('  random 是伪随机：只要拿到种子，整条序列就能算出来')
    r = random.Random(1)
    guess = random.Random(1)
    print('    Random(1) 的第一个数 ', r.random())
    print('    攻击者用 Random(1) 重现', guess.random(), '← 完全一致')
    print('  → 若种子取自时间戳（秒级），可尝试的范围只有几百个')
    print('  secrets 没有可设的种子，无法这样复现')

    # 用 secrets 实现无放回抽样
    population = list(range(1, 51))
    print('  secrets 实现无放回抽样（抽 6 个）：')
    picked = []
    pool = population[:]
    for _ in range(6):
        idx = secrets.randbelow(len(pool))
        picked.append(pool.pop(idx))
    print('    ', sorted(picked))


# -------------------------------------------------------------- 分布
def demo_distribution():
    random.seed(5)
    print('  gauss(mu=170, sigma=5) 10 个样本：')
    vals = [random.gauss(170, 5) for _ in range(10)]
    print('   ', [round(v, 1) for v in vals])

    big = [random.gauss(170, 5) for _ in range(10000)]
    mean = sum(big) / len(big)
    var = sum((x - mean) ** 2 for x in big) / len(big)
    print(f'  1 万样本 均值 {mean:.3f} 标准差 {var ** 0.5:.3f}'
          '（理论 170 / 5）')

    # 其他分布
    print('  betavariate(2, 5)      ', round(random.betavariate(2, 5), 4))
    print('  expovariate(1/10)      ', round(random.expovariate(1 / 10), 4))
    print('  triangular(1, 5, 3)    ', round(random.triangular(1, 5, 3), 4))
    print('  注：Python 3.11+ 还有 random.binomial / normal / poisson 等')


def main():
    print('=== 1. seed 与可复现性 ===')
    demo_seed()
    print('=== 2. 基本随机函数 ===')
    demo_basic()
    print('=== 3. choices 与 sample ===')
    demo_choices_sample()
    print('=== 4. 加权抽样三种写法 ===')
    demo_weighted()
    print('=== 5. 常用模式 ===')
    demo_patterns()
    print('=== 6. 安全随机：secrets ===')
    demo_secret()
    print('=== 7. random 为什么不能用于密码 ===')
    demo_compare_secret()
    print('=== 8. 概率分布函数 ===')
    demo_distribution()


if __name__ == '__main__':
    main()
