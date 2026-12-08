# 实例114：装饰器基础
#
# 题目：写一个最简装饰器，在不修改原函数代码的前提下增加功能，并保留原函数的元信息。
#
# 程序分析：装饰器本质是「接收函数、返回新函数」的高阶函数。
#           @deco 相当于 func = deco(func)。
#           必须用 functools.wraps 保留原函数的名字、文档字符串等。

import functools
import time

# 1) 最简装饰器：打印调用信息
def log_call(func):
    @functools.wraps(func)          # 关键：保留原函数的元信息
    def wrapper(*args, **kwargs):
        print(f'[调用] {func.__name__}(args={args}, kwargs={kwargs})')
        result = func(*args, **kwargs)
        print(f'[返回] {result}')
        return result
    return wrapper


@log_call
def add(a, b):
    """两数相加。"""
    return a + b


print(add(1, 2))
print('函数名仍是:', add.__name__)
print('文档字符串仍是:', add.__doc__)


# 2) 计时装饰器：实际项目里最常用
def timer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        cost = time.perf_counter() - start
        print(f'{func.__name__} 耗时 {cost * 1000:.2f} ms')
        return result
    return wrapper


@timer
def slow_sum(n):
    return sum(range(n))


print('结果:', slow_sum(1000000))

# 3) 不加 wraps 会怎样：元信息丢失
def bad_decorator(func):
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper


@bad_decorator
def greet():
    """打个招呼。"""
    return '你好'


print('不用 wraps:', greet.__name__, '| 文档:', greet.__doc__)
print('用 wraps  :', add.__name__, '| 文档:', add.__doc__)

# 4) 多个装饰器叠加：从下往上装饰，从上往下执行
def bold(func):
    @functools.wraps(func)
    def wrapper(*a, **kw):
        return f'**{func(*a, **kw)}**'
    return wrapper


def upper(func):
    @functools.wraps(func)
    def wrapper(*a, **kw):
        return func(*a, **kw).upper()
    return wrapper


@bold
@upper
def say(text):
    return text


# 等价于 say = bold(upper(say))：先 upper 再 bold
print(say('hello'))
