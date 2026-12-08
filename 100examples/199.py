# -*- coding: utf-8 -*-
"""199. copy 深浅拷贝

知识点：
  1. 赋值只是绑定同一对象（不是拷贝）
  2. 浅拷贝：外层新建，内层共享
  3. 深拷贝：递归复制所有层级
  4. 五种浅拷贝写法（copy.copy / 切片 / list() / dict() / copy 模块）
  5. 不可变对象与“看似失败”的拷贝
  6. deepcopy 的 memo 机制处理循环引用；自定义 __deepcopy__
"""

import copy


# ------------------------------------------------------------ 赋值陷阱
def demo_assign():
    a = [1, 2, 3]
    b = a                       # 只是多了一个名字
    b.append(4)
    print('  a = [1,2,3]; b = a')
    print('    b.append(4) 后')
    print('    a =', a, ' b =', b)
    print('    a is b ?', a is b, '← 同一个对象')
    print('    id(a) =', id(a), ' id(b) =', id(b))

    print('  嵌套情况更隐蔽：')
    inner = [1, 2]
    outer = [inner, 3]
    alias = outer
    alias[0].append(99)
    print('    原列表被改:', outer, '（alias 只是别名）')


def demo_shallow():
    print('  浅拷贝：外层是新列表，内层元素仍是同一个')
    inner = [1, 2]
    original = [inner, 3, (4, 5)]
    shallow = copy.copy(original)

    print('    original =', original)
    print('    shallow  =', shallow)
    print('    外层 is 关系   ', original is shallow, '← False，外层是新的')
    print('    内层列表 is 关系', original[0] is shallow[0], '← True，内层共享')
    print('    内层元组 is 关系', original[2] is shallow[2], '← True（不可变，共享无妨）')

    # 先演示“改外层不受影响”
    shallow.append('new')
    print('    先往 shallow 追加 "new"：')
    print('      original =', original, '← 没有 new，外层互不影响 ✓')
    print('      shallow  =', shallow)

    # 再演示“改内层会牵连”
    shallow[0].append(99)
    print('    再改 shallow[0]（内层列表）：')
    print('      original =', original, '← inner 被牵连了！')
    print('      shallow  =', shallow)


def demo_deep():
    print('  深拷贝：每一层都新建')
    inner = [1, 2]
    original = [inner, 3, {'k': [4, 5]}]
    deep = copy.deepcopy(original)

    print('    original =', original)
    print('    deep     =', deep)
    print('    外层 is    ', original is deep, '← False')
    print('    内层列表 is ', original[0] is deep[0], '← False，也是新建的')
    print('    嵌套 dict is', original[2] is deep[2], '← False')
    print('    更深的 list is', original[2]['k'] is deep[2]['k'], '← False')

    print('    复制完成时值相等：original == deep ?',
          copy.deepcopy(original) == original, '← True，内容一样')

    deep[0].append(99)
    deep[2]['k'].append(6)
    print('    改 deep 之后：')
    print('      original =', original, '← 完全不受影响 ✓')
    print('      deep     =', deep)
    print('    此时两者内容已不同：original == deep ?', original == deep)


def demo_shallow_variants():
    """浅拷贝的五种等价写法。"""
    src = [1, [2, 3], 4]
    variants = {
        'copy.copy(src)': copy.copy(src),
        'src[:]（切片）': src[:],
        'list(src)': list(src),
        '[x for x in src]': [x for x in src],
        'src * 1': src * 1,
        'copy.deepcopy(src)': copy.deepcopy(src),
    }
    print('  各种拷贝写法对比（src = [1, [2, 3], 4]）：')
    for name, v in variants.items():
        same_outer = v is src
        same_inner = v[1] is src[1]
        print(f'    {name:<22} 外层共享={same_outer!s:<5} 内层共享={same_inner!s:<5}')

    print('  字典的浅拷贝：')
    d = {'a': 1, 'b': [2, 3]}
    for name, v in [('copy.copy(d)', copy.copy(d)),
                    ('d.copy()', d.copy()),
                    ('dict(d)', dict(d)),
                    ('{**d}', {**d}),
                    ('copy.deepcopy(d)', copy.deepcopy(d))]:
        print(f'    {name:<20} 是同一对象={v is d!s:<5} '
              f'内层列表共享={v["b"] is d["b"]!s:<5}')

    print('  元组的“浅拷贝”直接返回自己（因为不可变）：')
    t = (1, 2, 3)
    print('    copy.copy(t) is t ?', copy.copy(t) is t, '← True，纯不可变，无需复制')
    t2 = ([1], 2)
    print('    含可变元素的元组 t2 = ([1], 2)')
    print('    copy.copy(t2) is t2 ?', copy.copy(t2) is t2,
          '← 元组本身仍不复制，但内层列表是共享的')
    print('    验证内层共享：copy.copy(t2)[0].append(2) 会改到 t2 →',
          (lambda v: (v[0].append(2), t2)[1])(copy.copy(t2)))
    print('    要真正隔离得用 deepcopy：',
          copy.deepcopy(t2)[0] is t2[0], '← False，内层新建')


def demo_immutable():
    """看起来“拷贝失败”的情况：小整数与字符串驻留。"""
    a = 256
    b = copy.copy(a)
    print('  小整数 256   copy.copy 后 a is b ?', a is b, '← True（驻留）')

    a2 = 1000
    b2 = copy.deepcopy(a2)
    print('  大整数 1000  deepcopy 后 a is b ?', a2 is b2,
          '← True，不可变对象直接返回同一个')

    s = 'hello'
    print('  字符串       copy.copy 后 is ?', copy.copy(s) is s)

    print('  对不可变对象做拷贝没有意义，Python 直接返回原对象')
    print('  → 但如果你以为“拷贝了就隔离”，遇到可变容器时就会踩坑')

    # 真正的问题：默认参数
    def bad_add(item, target=[]):
        target.append(item)
        return target

    print('  经典坑：默认参数是可变的')
    print('    bad_add(1) =', bad_add(1))
    print('    bad_add(2) =', bad_add(2), '← 累加了！')

    def good_add(item, target=None):
        if target is None:
            target = []
        target.append(item)
        return target

    print('    good_add(1) =', good_add(1))
    print('    good_add(2) =', good_add(2), '← 每次都是新列表 ✓')


def demo_nested_structure():
    """更贴近实际的场景：嵌套数据结构。"""
    # 典型的“表格”结构
    matrix = [[0] * 3 for _ in range(3)]
    print('  正确的二维数组初始化 [[0]*3 for _ in range(3)]：')
    matrix[1][1] = 9
    for row in matrix:
        print('   ', row)

    print('  错误写法 [[0]*3]*3：')
    wrong = [[0] * 3] * 3
    wrong[1][1] = 9
    for row in wrong:
        print('   ', row, end='')
        print('  ← 三行是同一个对象' if row is wrong[0] else '')
    print('  → 外层 * 3 复制的是三个指向同一内层列表的引用')

    # 配置字典合并
    print('  配置合并的坑：')
    base = {'db': {'host': 'localhost', 'port': 5432}, 'debug': False}

    # 错误做法：浅合并后再改内层
    bad = {**base, 'debug': True}
    bad['db']['host'] = 'prod.db.com'
    print('    浅合并 {**base} 后改 db.host：')
    print('      base 变成', base)
    print('      ↑ db.host 被改成 prod.db.com，原始配置被污染了！')

    # 正确做法：先深拷贝再合并
    base2 = {'db': {'host': 'localhost', 'port': 5432}, 'debug': False}
    good = copy.deepcopy(base2)
    good.update({'debug': True})
    good['db']['host'] = 'prod.db.com'
    print('    deepcopy 后合并再改：')
    print('      base2 仍是', base2, '✓ 未被污染')
    print('      good 是', good)


# ------------------------------------------------------- 循环引用与自定义
def demo_cycle():
    """deepcopy 用 memo 字典处理循环引用，不会无限递归。"""
    a = {'name': 'a'}
    b = {'name': 'b'}
    a['peer'] = b
    b['peer'] = a          # 互相引用，形成环

    print('  a 与 b 互相引用')
    print('    a["peer"]["peer"] is a ?', a['peer']['peer'] is a)

    d = copy.deepcopy(a)
    print('  deepcopy 后：')
    print('    d is a ?', d is a)
    print('    d["peer"] is b ?', d['peer'] is b, '← False，新建的')
    print('    d["peer"]["peer"] is d ?', d['peer']['peer'] is d,
          '← True，环结构被正确重建')
    print('  → deepcopy 内部用 memo（id → 新对象）字典避免无限递归')

    # 自己实现简化版 deepcopy 理解 memo
    def my_deepcopy(obj, memo=None):
        if memo is None:
            memo = {}
        oid = id(obj)
        if oid in memo:
            return memo[oid]          # 已经复制过，直接返回副本
        if isinstance(obj, dict):
            new = {}
            memo[oid] = new           # 先登记再递归，环才走得通
            for k, v in obj.items():
                new[my_deepcopy(k, memo)] = my_deepcopy(v, memo)
            return new
        if isinstance(obj, list):
            new = []
            memo[oid] = new
            new.extend(my_deepcopy(x, memo) for x in obj)
            return new
        return obj                    # 不可变对象直接返回

    mine = my_deepcopy(a)
    print('  手写 my_deepcopy 结果：')
    print('    my is a ?', mine is a)
    print('    mine["peer"]["peer"] is mine ?', mine['peer']['peer'] is mine)
    print('  → 关键在于“先 memo 登记，再递归子元素”')


class Node:
    """自定义拷贝行为：只复制必要字段。"""

    def __init__(self, name, cache=None):
        self.name = name
        self.cache = cache if cache is not None else {}
        self.parent = None

    def __deepcopy__(self, memo):
        # 不复制 parent（避免把整棵树带进来），也不复制 cache（缓存应重建）
        new = Node(self.name)
        memo[id(self)] = new
        return new

    def __repr__(self):
        return f'Node({self.name!r}, cache={self.cache})'


def demo_custom_deepcopy():
    root = Node('root')
    root.cache['big'] = 'x' * 100
    child = Node('child')
    child.parent = root
    root.child = child

    # 默认 deepcopy 会把 parent 一路带回去，导致复制整棵树
    manual = copy.deepcopy(child)
    print('  自定义 __deepcopy__ 后：')
    print('    新节点        ', manual)
    print('    cache 空了吗   ', manual.cache == {}, '← 没复制缓存')
    print('    parent 清空了  ', manual.parent is None, '← 没复制父引用')
    print('    name 保留了    ', manual.name == child.name)

    print('  如果不定义 __deepcopy__，默认行为会递归复制 parent，')
    print('    结果等于把整棵树都复制一遍（有环时会靠 memo 兜住）')

    # 实际例子：copy 一个带锁的对象会失败
    import threading
    lock = threading.Lock()

    class WithLock:
        def __init__(self):
            self.lock = threading.Lock()

    try:
        copy.deepcopy(WithLock())
    except TypeError as e:
        print('  含 threading.Lock 的对象 deepcopy 会失败：')
        print('   ', str(e)[:70])

    class WithLockFixed:
        def __init__(self):
            self.lock = threading.Lock()

        def __deepcopy__(self, memo):
            new = WithLockFixed()
            memo[id(self)] = new
            return new          # 不复制锁，新建一个

    print('  定义 __deepcopy__ 跳过锁之后：',
          type(copy.deepcopy(WithLockFixed())).__name__, '✓')


def demo_performance():
    """深拷贝的开销随嵌套深度和数据量急剧上升。"""
    import time
    n = 2000
    data = [{'id': i, 'tags': [f't{j}' for j in range(5)],
             'meta': {'a': i, 'b': [i, i * 2]}} for i in range(n)]
    print(f'  数据规模：{n} 条嵌套字典')

    t0 = time.perf_counter()
    s = copy.copy(data)
    t1 = time.perf_counter()
    d = copy.deepcopy(data)
    t2 = time.perf_counter()

    print(f'    copy.copy   {(t1 - t0) * 1000:>7.2f} ms（只复制外层列表）')
    print(f'    deepcopy    {(t2 - t1) * 1000:>7.2f} ms（递归全部）')
    print(f'    差距        {(t2 - t1) / max(t1 - t0, 1e-9):>7.0f} 倍')

    # 手写构造往往比 deepcopy 快
    t3 = time.perf_counter()
    fast = [{'id': r['id'], 'tags': list(r['tags']),
             'meta': {'a': r['meta']['a'], 'b': list(r['meta']['b'])}}
            for r in data]
    t4 = time.perf_counter()
    print(f'    手写构造    {(t4 - t3) * 1000:>7.2f} ms（已知结构时最快）')
    print(f'    内容相等    {fast == d}')

    print('  建议：')
    print('    · 结构固定且已知 → 手写构造，类型可控、速度快')
    print('    · 结构复杂/不确定 → deepcopy，安全省事')
    print('    · 只读共享 → 不拷贝，用不可变数据（tuple / frozenset）')
    print('    · 大列表只想追加 → 用 list(a) 浅拷贝就够')


def main():
    print('=== 1. 赋值不是拷贝 ===')
    demo_assign()
    print('=== 2. 浅拷贝 ===')
    demo_shallow()
    print('=== 3. 深拷贝 ===')
    demo_deep()
    print('=== 4. 各种拷贝写法对比 ===')
    demo_shallow_variants()
    print('=== 5. 不可变对象与默认参数陷阱 ===')
    demo_immutable()
    print('=== 6. 嵌套结构实战 ===')
    demo_nested_structure()
    print('=== 7. 循环引用与 memo ===')
    demo_cycle()
    print('=== 8. 自定义 __deepcopy__ ===')
    demo_custom_deepcopy()
    print('=== 9. 性能考量 ===')
    demo_performance()


if __name__ == '__main__':
    main()
