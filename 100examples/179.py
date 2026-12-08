# 题目：namedtuple 具名元组
# namedtuple 的价值：既保留了元组的轻量与不可变，又能用属性名访问。
# 相比 dataclass：
#   namedtuple  不可变、内存更小、能和元组互操作、可直接解包
#   dataclass   可变、支持默认值/校验/继承、可读性更好
#
# 一个不太为人知的用法：namedtuple 是「函数返回多值」的最佳载体，
# 比返回 dict 更省内存，比返回裸元组更可读。

from collections import namedtuple
import sys


Point = namedtuple('Point', ['x', 'y'])
Point2 = namedtuple('Point2', 'x y', defaults=[0, 0])       # 带默认值
Person = namedtuple('Person', 'name age city', defaults=['未知', 0, '未知'])


# 用 _replace 返回新对象而不是就地修改
def move(p, dx, dy):
    return p._replace(x=p.x + dx, y=p.y + dy)


# 从 dict 构造
def point_from_dict(d):
    return Point(**{k: d[k] for k in Point._fields if k in d})


def dict_from_nt(nt):
    return dict(nt._asdict())


def compare_with_tuple():
    """和普通元组互操作：可以拼接、解包、比较。"""
    p = Point(1, 2)
    t = (1, 2)
    return {
        'p == (1,2)': p == t,
        'p + (3,)': p + (3,),
        '(0,) + p': (0,) + p,
        '解包': (lambda a, b: (b, a))(*p),
        'len/sum': (len(p), sum(p)),
        'hash 相同': hash(p) == hash(t),
    }


if __name__ == '__main__':
    print('=== 1. 基本用法 ===')
    p = Point(3, 4)
    print('  创建:', p)
    print('  属性访问: p.x =', p.x, ' p.y =', p.y)
    print('  下标访问: p[0] =', p[0], ' p[1] =', p[1])
    print('  解包    : x, y =', p)
    print('  字段名  :', Point._fields)
    print('  不可变  :', end=' ')
    try:
        p.x = 10
    except AttributeError as e:
        print(e)
    print()

    print('=== 2. 与元组完全兼容 ===')
    for k, v in compare_with_tuple().items():
        print(f'  {k:14}: {v}')
    print()

    print('=== 3. 默认值 ===')
    p2 = Point2()
    p3 = Point2(5)
    p4 = Point2(5, 6)
    print('  Point2()      ->', p2)
    print('  Point2(5)     ->', p3)
    print('  Point2(5, 6)  ->', p4)
    print('  defaults:', Point2._field_defaults)
    print()

    print('=== 4. _replace 创建新对象 ===')
    a = Point(1, 2)
    b = move(a, 10, 20)
    print('  原对象  :', a)
    print('  _replace:', b)
    print('  是同一个对象吗:', a is b)
    print()

    print('=== 5. 与 dict 互转 ===')
    d = {'x': 7, 'y': 8}
    print('  dict -> namedtuple:', point_from_dict(d))
    print('  namedtuple -> dict:', dict_from_nt(Point(3, 4)))
    print('  _asdict 返回的是 OrderedDict（3.8+ 就是普通 dict）')
    print()

    print('=== 6. 作为函数返回多值 ===')
    Stats = namedtuple('Stats', 'count total mean min max')

    def analyze(nums):
        return Stats(len(nums), sum(nums), sum(nums) / len(nums),
                     min(nums), max(nums))

    s = analyze([3, 1, 4, 1, 5, 9, 2, 6])
    print('  返回值:', s)
    print('  用属性 : 平均', s.mean, ' 最大', s.max)
    print('  可解包 :', (lambda c, t, m, lo, hi: f'{c} 个，{lo}~{hi}') (*s))
    print('  比返回 dict 省内存，比返回裸元组可读')
    print()

    print('=== 7. 内存占用对比 ===')
    class PointClass:
        __slots__ = ('x', 'y')

        def __init__(self, x, y):
            self.x = x
            self.y = y

    class PointDict:
        def __init__(self, x, y):
            self.x = x
            self.y = y

    items = {
        'tuple      ': (1, 2),
        'namedtuple ': Point(1, 2),
        'slots 类   ': PointClass(1, 2),
        '普通类     ': PointDict(1, 2),
        'dict       ': {'x': 1, 'y': 2},
    }
    for name, obj in items.items():
        print(f'  {name}: {sys.getsizeof(obj):3} 字节', end='')
        if hasattr(obj, '__dict__'):
            print(f' + __dict__ {sys.getsizeof(obj.__dict__)} 字节 = '
                  f'{sys.getsizeof(obj) + sys.getsizeof(obj.__dict__)}')
        else:
            print()
    print('  说明：__slots__ 类最省（没有 __dict__ 也没有元组结构），')
    print('        namedtuple 与元组同尺寸；普通类最贵，因为要额外维护 __dict__。')
    print()

    print('=== 8. 排序与去重 ===')
    points = [Point(3, 1), Point(1, 5), Point(3, 0), Point(1, 2)]
    print('  原始:', points)
    print('  默认按字段顺序排序:', sorted(points))
    print('  按 y 排序:', sorted(points, key=lambda p: p.y))
    print('  去重（元组可哈希）:', list(set(points)))
    print()

    print('=== 9. 用 namedtuple 代替魔法下标 ===')
    # 反例：下标访问，代码里全是 data[2]，看不出含义
    rows = [('张三', 88, 92), ('李四', 75, 60)]
    Row = namedtuple('Row', 'name chinese math')
    typed = [Row(*r) for r in rows]
    print('  裸元组写法: r[1] + r[2] ->', [r[1] + r[2] for r in rows])
    print('  具名写法  : r.chinese + r.math ->', [r.chinese + r.math for r in typed])
    print('  后者一眼能看懂，且不影响性能')
    print()

    print('=== 10. 命名冲突的处理 ===')
    try:
        namedtuple('Bad', ['class', 'def'])
    except ValueError as e:
        print('  用关键字做字段名:', e)
    Safe = namedtuple('Safe', ['class_', 'def_'], rename=True)
    print('  rename=True 自动改名:', Safe._fields)
    print()

    print('=== 11. 什么时候该用 dataclass ===')
    for line in ['需要可变（要能就地改字段）  -> dataclass',
                 '需要类型校验/默认值工厂    -> dataclass',
                 '需要继承与方法            -> dataclass 更好写',
                 '只做轻量数据载体、追求内存 -> namedtuple',
                 '要与元组互操作/可解包     -> namedtuple']:
        print('  - ' + line)
