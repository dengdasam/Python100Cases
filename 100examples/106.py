# 实例106：dataclass 数据类
#
# 题目：用 dataclass 替代手写 __init__ / __repr__ / __eq__，只描述「有哪些字段」。
#
# 程序分析：@dataclass 会自动根据字段生成 __init__、__repr__、__eq__ 等方法。
#           它适合「主要是存数据」的类；含大量业务逻辑的类手写更合适。

from dataclasses import dataclass, field

# 对比：手写版要重复写一堆样板代码
class PointManual:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f'PointManual(x={self.x}, y={self.y})'

    def __eq__(self, other):
        return (self.x, self.y) == (other.x, other.y)


# dataclass 版：字段即声明
@dataclass
class Point:
    x: int
    y: int


p1 = Point(1, 2)
p2 = Point(1, 2)
print(p1)
print('相等判断:', p1 == p2, '| 手写版:', PointManual(1, 2) == PointManual(1, 2))


# 带默认值：有默认值的字段必须排在无默认值的后面
@dataclass
class Student:
    name: str
    score: int = 0
    tags: list[str] = field(default_factory=list)   # 可变默认值必须用 factory


s1 = Student("张三", 90)
s2 = Student("李四")
s2.tags.append("插班生")
print(s1)
print(s2)


# 证明 default_factory 的必要性：不用 factory 会让所有实例共享同一个列表
@dataclass
class Bad:
    items: list = field(default_factory=list)


b1, b2 = Bad(), Bad()
b1.items.append(1)
print('b1:', b1.items, '| b2:', b2.items, '(互不影响)')


# 也可以定义方法，dataclass 不限制业务逻辑
@dataclass
class Rectangle:
    width: float
    height: float

    @property
    def area(self) -> float:
        return self.width * self.height

    def scale(self, k: float) -> 'Rectangle':
        return Rectangle(self.width * k, self.height * k)


r = Rectangle(3, 4)
print('面积:', r.area)
print('放大 2 倍:', r.scale(2), '面积:', r.scale(2).area)

# asdict 转成普通字典，方便写 JSON
from dataclasses import asdict

print(asdict(r))
