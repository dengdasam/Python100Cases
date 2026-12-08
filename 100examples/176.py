# 题目：Counter 计数器
# Counter 是 dict 的子类，专门用于计数。它比手写 dict 好在：
#   - 缺键返回 0 而不是 KeyError
#   - 支持 + - & | 四种集合运算（并、差、交、最大）
#   - 自带 most_common / elements / total
# 注意：Counter 的算术运算会丢弃 0 和负数，这和普通 dict 不同。

from collections import Counter


def count_items(seq):
    return Counter(seq)


def subtract_demo():
    """减法会保留正数，负数被丢掉。"""
    a = Counter('aabbc')
    b = Counter('abdd')
    print('  a       :', dict(a))
    print('  b       :', dict(b))
    print('  a - b   :', dict(a - b), '<- 负数结果被丢弃')
    print('  手动减  :', {k: a[k] - b[k] for k in set(a) | set(b)})
    print()


def operator_demo():
    a = Counter('aabbc')
    b = Counter('abdd')
    print('  a + b (相加):', dict(a + b))
    print('  a - b (相减):', dict(a - b))
    print('  a & b (交集，取小):', dict(a & b))
    print('  a | b (并集，取大):', dict(a | b))
    print()


def element_demo():
    """elements() 按计数展开，是 most_common 的逆操作。"""
    c = Counter({'a': 2, 'b': 1})
    print('  Counter:', dict(c))
    print('  elements():', sorted(c.elements()))
    print('  total():', c.total())
    print()


def missing_key():
    c = Counter('abc')
    print('  c["z"]     =', c['z'], '<- 不抛异常，返回 0')
    print('  "z" in c   =', 'z' in c, '<- 但 in 判断是 False')
    print('  这是 Counter 和 defaultdict 的重要区别')
    print()


def top_k(seq, k=3):
    return Counter(seq).most_common(k)


def most_common_ties():
    """计数相同时，most_common 按首次出现顺序，这是稳定行为。"""
    c = Counter('abracadabra')
    return c.most_common()


def update_from_mapping():
    c = Counter()
    c.update(['a', 'b', 'a'])
    c.update({'a': 2, 'c': 1})
    c.update('ab')
    return dict(c)


if __name__ == '__main__':
    print('=== 基本计数 ===')
    words = ['apple', 'banana', 'apple', 'cherry', 'banana', 'apple']
    c = count_items(words)
    print('  数据:', words)
    print('  计数:', dict(c))
    print('  Top 2:', c.most_common(2))
    print()

    print('=== 统计字符串字符频次 ===')
    text = 'abracadabra'
    print(f'  {text!r}')
    for ch, n in Counter(text).most_common():
        print(f'    {ch} {n} {"█" * n}')
    print()

    print('=== 四种集合运算 ===')
    operator_demo()

    print('=== 减法丢负数 ===')
    subtract_demo()

    print('=== elements / total ===')
    element_demo()

    print('=== 缺键不报错 ===')
    missing_key()

    print('=== update 的三种入参 ===')
    print(' ', update_from_mapping())
    print()

    print('=== 实用场景 1：统计文件后缀 ===')
    files = ['a.py', 'b.py', 'c.md', 'd.txt', 'e.py', 'f.md']
    ext = Counter(f.rsplit('.', 1)[-1] for f in files)
    print('  文件:', files)
    print('  后缀:', dict(ext))
    print('  最多的:', ext.most_common(1)[0])
    print()

    print('=== 实用场景 2：找出现最多的 k 个元素 ===')
    seq = [1, 1, 2, 3, 3, 3, 4, 4, 4, 4]
    print('  数据:', seq)
    print('  Top 3:', top_k(seq, 3))
    print()

    print('=== 实用场景 3：判断两个词是否字母异位 ===')
    def is_anagram(a, b):
        return Counter(a.lower()) == Counter(b.lower())
    for a, b in [('listen', 'silent'), ('abc', 'abd'), ('Dormitory', 'dirtyroom')]:
        print(f'  {a:12} vs {b:12} -> {is_anagram(a, b)}')
    print()

    print('=== 实用场景 4：从 list 的 dict 里按字段计数 ===')
    logs = [
        {'level': 'INFO', 'module': 'order'},
        {'level': 'ERROR', 'module': 'pay'},
        {'level': 'INFO', 'module': 'pay'},
        {'level': 'INFO', 'module': 'order'},
        {'level': 'WARN', 'module': 'stock'},
    ]
    print('  按 level:', dict(Counter(d['level'] for d in logs)))
    print('  按 module:', dict(Counter(d['module'] for d in logs)))
    print('  组合 (level, module):', dict(Counter((d['level'], d['module']) for d in logs)))
    print()

    print('=== 实用场景 5：多重集比较 ===')
    a = Counter('aab')
    b = Counter('abb')
    print('  a =', dict(a), ' b =', dict(b))
    print('  a == b:', a == b)
    print('  a 是否是 b 的子集（每个 key 计数都 <= b）:', not (a - b))
    print()

    print('=== 注意事项 ===')
    for note in [
        'Counter 的 + - & | 会静默丢掉 0/负数，需要保留时用 subtract()',
        'subtract() 是就地操作，会保留负数结果',
        'most_common() 不传参数时按计数降序，同计数保持插入顺序',
        'Counter 是 dict 子类，所以 dict 的所有方法都能用',
    ]:
        print('  - ' + note)

    c1 = Counter('aab')
    c2 = Counter('aabbcc')
    c1.subtract(c2)
    print('  subtract 后:', dict(c1), '<- 保留了负数')
