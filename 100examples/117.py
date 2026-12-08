# 实例117：functools.partial
#
# 题目：用 partial 固定函数的部分参数，生成一个新函数，常用于回调、map 批量处理。
#
# 程序分析：partial(func, *args, **kwargs) 返回一个「预填了部分参数」的可调用对象。
#           调用时新传入的参数会追加在后面，或覆盖已固定的关键字参数。

import functools

# 1) 固定参数，得到更简单的函数
def power(base, exponent):
    return base ** exponent


square = functools.partial(power, exponent=2)
cube = functools.partial(power, exponent=3)
print('3 的平方:', square(3))
print('3 的立方:', cube(3))

# 2) 配合 map 做批量转换
# 注意：base=2 时字符串里只能出现 0/1，'20' 这种会报 ValueError
data = ['1010', '1111', '11001']
to_binary = functools.partial(int, base=2)
print('二进制解析:', list(map(to_binary, data)))

print('十进制解析:', list(map(int, ['10', '20', '30'])))

# 3) 固定位置参数：新参数追加在后面
def greet(greeting, name):
    return f'{greeting}, {name}!'


say_hi = functools.partial(greet, '你好')
print(say_hi('张三'))
print(say_hi('李四'))

# 4) 覆盖已固定的关键字参数
default_log = functools.partial(print, sep=' | ', end=' <完>\n')
default_log('A', 'B', 'C')

# 5) 回调场景：sorted 的 key 需要单参数函数
def by_field(item, field):
    return item[field]


records = [{'name': '张三', 'age': 30}, {'name': '李四', 'age': 25}]
print(sorted(records, key=functools.partial(by_field, field='age')))

# 6) partial 对象有 func / args / keywords 属性
p = functools.partial(power, exponent=2)
print('原函数:', p.func.__name__, '| 固定参数:', p.args, p.keywords)

# 7) partialmethod：在类里固定方法的参数
class Calculator:
    def multiply(self, factor, value):
        return factor * value

    double = functools.partialmethod(multiply, 2)
    triple = functools.partialmethod(multiply, 3)


calc = Calculator()
print('5 的两倍:', calc.double(5))
print('5 的三倍:', calc.triple(5))
