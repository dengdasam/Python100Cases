# 实例104：解包进阶
#
# 题目：演示星号解包的常见用法：函数返回多值、中间元素收集、合并容器、传参与构造。
#
# 程序分析：* 用于可迭代对象（列表/元组/生成器），** 用于字典（键值对）。
#           解包支持任意位置，但同一个赋值里只能出现一个 *。

# 1) 函数返回多值，直接拆开
def min_max(numbers):
    return min(numbers), max(numbers)


low, high = min_max([5, 2, 9, 1])
print(low, high)

# 2) 取首尾，中间用 * 收集
first, *middle, last = [1, 2, 3, 4, 5]
print(first, middle, last)

head, *rest = "abcdef"
print(head, rest)

# 3) 只想要中间某几个
nums = [10, 20, 30, 40, 50, 60]
*_, second_last, last2 = nums
print(second_last, last2)

# 4) 合并容器
a, b = [1, 2], [3, 4]
print([*a, *b])
print((*a, *b))
print({*a, *b})
merged = {**{'x': 1}, **{'y': 2}}
print(merged)


# 5) 合并字典时后面的覆盖前面
d1 = {'a': 1, 'b': 2}
d2 = {'b': 20, 'c': 30}
print({**d1, **d2})

# 6) 函数调用时拆包
def distance(x1, y1, x2, y2):
    return ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5


point_a = (0, 0)
point_b = (3, 4)
print(distance(*point_a, *point_b))

kwargs = {'x1': 0, 'y1': 0, 'x2': 6, 'y2': 8}
print(distance(**kwargs))

# 7) 生成器也可以解包（会一次性耗尽）
def gen():
    yield from range(3)


x, y, z = gen()
print(x, y, z)

# 8) 嵌套解包
matrix = [[1, 2], [3, 4]]
(a1, b1), (a2, b2) = matrix
print(a1, b1, a2, b2)
