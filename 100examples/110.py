# 实例110：match 解构
#
# 题目：用 match 直接拆开列表、字典、对象的内部结构，一步完成「判断 + 取值」。
#
# 程序分析：列表模式 [a, b] 要求长度匹配，[*rest] 可收集剩余；
#           字典模式只看指定的键，多余键会被忽略；
#           类模式 ClassName(attr=pattern) 可以按属性匹配。

# 1) 序列解构
def describe_point(p):
    match p:
        case [0, 0]:
            return '原点'
        case [x, 0]:
            return f'X 轴上的点，x={x}'
        case [0, y]:
            return f'Y 轴上的点，y={y}'
        case [x, y]:
            return f'普通点 ({x}, {y})'
        case _:
            return '其它'


for p in ([0, 0], [5, 0], [0, 7], [3, 4], [1, 2, 3]):
    print(p, '->', describe_point(p))

# 2) 用星号收集剩余元素
def head_tail(seq):
    match seq:
        case []:
            return '空'
        case [only]:
            return f'只有一个元素 {only}'
        case [first, *rest]:
            return f'首元素 {first}，其余 {rest}'


for seq in ([], [9], [1, 2, 3]):
    print(head_tail(seq))

# 3) 字典模式：只校验出现了哪些键
def handle_command(cmd):
    match cmd:
        case {'action': 'add', 'value': v}:
            return f'新增 {v}'
        case {'action': 'remove', 'value': v}:
            return f'删除 {v}'
        case {'action': 'list'}:
            return '列出全部'
        case _:
            return '未知命令'


for c in ({'action': 'add', 'value': 10},
          {'action': 'remove', 'value': 3, 'force': True},
          {'action': 'list'},
          {'action': 'xyz'}):
    print(handle_command(c))

# 4) 类模式：按属性解构
class Point:
    __match_args__ = ('x', 'y')      # 声明位置匹配的顺序

    def __init__(self, x, y):
        self.x = x
        self.y = y


def where(p):
    match p:
        case Point(x=0, y=0):
            return '原点'
        case Point(x=0, y=y):
            return f'纵轴上 y={y}'
        case Point(x=x, y=0):
            return f'横轴上 x={x}'
        case Point(x=x, y=y):        # 也写成 case Point(x, y)
            return f'({x}, {y})'


for p in (Point(0, 0), Point(0, 5), Point(3, 0), Point(1, 2)):
    print(where(p))


# 5) 嵌套解构：一步拆两层
def parse_event(event):
    match event:
        case {'type': 'click', 'pos': [x, y]}:
            return f'点击 ({x}, {y})'
        case {'type': 'key', 'key': k}:
            return f'按键 {k}'
        case _:
            return '其它事件'


print(parse_event({'type': 'click', 'pos': [100, 250]}))
print(parse_event({'type': 'key', 'key': 'Enter'}))
