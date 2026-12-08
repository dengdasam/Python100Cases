# 实例103：位置参数与关键字参数
#
# 题目：演示 Python 的三种参数特化形式：仅位置参数、仅关键字参数、以及全部收集。
#
# 程序分析：函数签名里 / 之前是「仅位置」，* 之后是「仅关键字，
#           *args 收集多余位置参数，**kwargs 收集多余关键字参数。
#           顺序固定：普通参数 -> *args -> 仅关键字 -> **kwargs。

# 1) 仅位置参数：调用时写成 name=... 会报 TypeError
def pos_only(a, b, /, c):
    return a + b + c


print(pos_only(1, 2, 3))
print(pos_only(1, 2, c=10))

# 2) 仅关键字参数：* 之后必须显式写参数名
def kw_only(*, x, y):
    return x * y


print(kw_only(x=3, y=4))

try:
    kw_only(3, 4)
except TypeError as e:
    print('按位置传参会报错:', e)


# 3) 混合：普通 + *args + 仅关键字 + **kwargs
def mixed(a, b, /, *args, sep='-', **kwargs):
    print('a,b       =', a, b)
    print('args      =', args)
    print('sep       =', sep)
    print('kwargs    =', kwargs)


mixed(1, 2, 3, 4, 5, sep='|', extra=9)


# 4) 实际用途：避免调用方误用关键字，或强制可读性
def draw_box(width, height, *, fill=False, border='-'):
    """绘制规则：width/height 是位置参数，样式类参数是仅关键字，防止位置顺序搞混。"""
    line = '|' + ' ' * width + '|'
    print('+' + border * width + '+')
    for _ in range(height):
        print(line)
    print('+' + border * width + '+')
    if fill:
        print('已填充')


draw_box(5, 2, border='=')


# 5) 用 inspect 查看签名
import inspect

print(inspect.signature(mixed))
