# 现代 Python 特性

> 本文件收录 25 道题目。完整索引见 [README](../README.md)。

| 编号 | 题目 | 源码 |
|:--:|:--|:--:|
| 101 | f-string 格式化大全 | [查看](../100examples/101.py) |
| 102 | 海象运算符 | [查看](../100examples/102.py) |
| 103 | 位置参数与关键字参数 | [查看](../100examples/103.py) |
| 104 | 解包进阶 | [查看](../100examples/104.py) |
| 105 | 类型注解基础 | [查看](../100examples/105.py) |
| 106 | dataclass 数据类 | [查看](../100examples/106.py) |
| 107 | dataclass 排序与不可变 | [查看](../100examples/107.py) |
| 108 | Enum 枚举 | [查看](../100examples/108.py) |
| 109 | match 模式匹配 | [查看](../100examples/109.py) |
| 110 | match 解构 | [查看](../100examples/110.py) |
| 111 | 推导式进阶 | [查看](../100examples/111.py) |
| 112 | 生成器表达式与 yield | [查看](../100examples/112.py) |
| 113 | 生成器流水线 | [查看](../100examples/113.py) |
| 114 | 装饰器基础 | [查看](../100examples/114.py) |
| 115 | 带参数的装饰器 | [查看](../100examples/115.py) |
| 116 | functools.lru_cache | [查看](../100examples/116.py) |
| 117 | functools.partial | [查看](../100examples/117.py) |
| 118 | 上下文管理器 with | [查看](../100examples/118.py) |
| 119 | contextlib 简化写法 | [查看](../100examples/119.py) |
| 120 | 异常处理进阶 | [查看](../100examples/120.py) |
| 121 | assert 与 __debug__ | [查看](../100examples/121.py) |
| 122 | 字符串方法进阶 | [查看](../100examples/122.py) |
| 123 | 格式化规范 format spec | [查看](../100examples/123.py) |
| 124 | 属性 property | [查看](../100examples/124.py) |
| 125 | 类方法与静态方法 | [查看](../100examples/125.py) |

---

## 实例101：f-string 格式化大全

**程序分析：**用 f-string 完成常见的格式化需求：对齐、填充、千分位、百分比、精度控制， 以及在 f-string 里直接写表达式和调用函数。 f-string 的格式规范写作 {值:格式}，完整语法是 [[填充]对齐][符号][#][0][宽度][,][.精度][类型] 对齐符号：> 右对齐、< 左对齐、^ 居中、= 数字符号后对齐。

```python
name = "Python"
version = 3.13
price = 128.5

# 1) 基本插值
print(f"{name} {version}")

# 2) 对齐：宽度 10，分别右 / 左 / 居中对齐，用 - 填充
print(f"|{name:>10}|")
print(f"|{name:<10}|")
print(f"|{name:^10}|")
print(f"|{name:-^10}|")

# 3) 数字：千分位、宽度补零、保留小数
print(f"{1234567:,}")
print(f"{42:05d}")
print(f"{3.14159:.3f}")

# 4) 百分比与科学计数法
print(f"{0.876:.1%}")
print(f"{12345:.2e}")

# 5) 符号控制：+ 强制显示正号
print(f"{5:+d} {(-5):+d}")

# 6) f-string 里直接写表达式和调用函数
nums = [3, 1, 4, 1, 5]
print(f"长度={len(nums)}, 和={sum(nums)}, 最大值={max(nums)}")
print(f"平均={sum(nums) / len(nums):.2f}")

# 7) 嵌套：格式规范本身也可以是变量
width = 12
print(f"|{price:{width}.2f}|")

# 8) Python 3.12+ 允许在 f-string 里用相同的引号（3.11 及以前会报错）
print(f"{"嵌套引号"}")
```

运行结果：

```text
Python 3.13
|    Python|
|Python    |
|  Python  |
|--Python--|
1,234,567
00042
<FLOAT>
87.6%
1.23e+04
+5 -5
长度=5, 和=14, 最大值=5
平均=2.80
|      128.50|
嵌套引号
```

---

## 实例102：海象运算符

**程序分析：**用海象运算符 := 在表达式中完成赋值，简化 while 循环与列表推导式。 := 的正式名称是「赋值表达式」，它把赋值变成有返回值的表达式。 常见用途：① while 循环里避免重复调用；② 推导式里复用计算结果。

```python
import re

# 1) while 循环：传统写法要写两遍 input
text = "123"


def next_value(seq):
    """模拟一个逐个产出数据的函数。"""
    for item in seq:
        yield item


it = next_value("12a3")
value = next(it)                 # 传统写法：循环外先读一次
while value != 'a':
    value = next(it)             # 循环内再读一次，逻辑重复

# 用海象改写：一次读取，读到的值直接参与判断
it = next_value("12a3")
while (value := next(it)) != 'a':
    print('读到数字', value)

# 2) 推导式里复用中间结果
words = ['hello', 'hi', 'wonderful', 'ok', 'excellent']
long_words = [w.upper() for w in words if (n := len(w)) > 3]
print(long_words)

# 上面如果不开海象，就得写两遍 len(w)：[w.upper() for w in words if len(w) > 3]
# 海象的好处是 n 在表达式里可用，例如把长度也带进结果
with_len = [(w, n) for w in words if (n := len(w)) > 3]
print(with_len)

# 3) 正则匹配：一边判断一边取结果
pattern = re.compile(r'\d+')
line = "订单号 20260115 金额 128"
if (m := pattern.search(line)):
    print('找到数字:', m.group())

# 4) 读文件直到读完
data = ["第一行", "", "第三行"]


def readline(seq):
    return seq.pop(0) if seq else ''


chunks = []
while (chunk := readline(data)):
    chunks.append(chunk)
print(chunks)
```

运行结果：

```text
读到数字 1
读到数字 2
['HELLO', 'WONDERFUL', 'EXCELLENT']
[('hello', 5), ('wonderful', 9), ('excellent', 9)]
找到数字: 20260115
['第一行']
```

---

## 实例103：位置参数与关键字参数

**程序分析：**演示 Python 的三种参数特化形式：仅位置参数、仅关键字参数、以及全部收集。 函数签名里 / 之前是「仅位置」，* 之后是「仅关键字， *args 收集多余位置参数，**kwargs 收集多余关键字参数。 顺序固定：普通参数 -> *args -> 仅关键字 -> **kwargs。 1) 仅位置参数：调用时写成 name=... 会报 TypeError

```python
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
```

运行结果：

```text
6
13
12
按位置传参会报错: kw_only() takes 0 positional arguments but 2 were given
a,b       = 1 2
args      = (3, 4, 5)
sep       = |
kwargs    = {'extra': 9}
+=====+
|     |
|     |
+=====+
(a, b, /, *args, sep='-', **kwargs)
```

---

## 实例104：解包进阶

**程序分析：**演示星号解包的常见用法：函数返回多值、中间元素收集、合并容器、传参与构造。 * 用于可迭代对象（列表/元组/生成器），** 用于字典（键值对）。 解包支持任意位置，但同一个赋值里只能出现一个 *。 1) 函数返回多值，直接拆开

```python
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
```

运行结果：

```text
1 9
1 [2, 3, 4] 5
a ['b', 'c', 'd', 'e', 'f']
50 60
[1, 2, 3, 4]
(1, 2, 3, 4)
{1, 2, 3, 4}
{'x': 1, 'y': 2}
{'a': 1, 'b': 20, 'c': 30}
5.0
10.0
0 1 2
1 2 3 4
```

---

## 实例105：类型注解基础

**程序分析：**给变量、函数、容器加上类型注解，并用 typing 表达可选值、联合类型与嵌套结构。 Python 的注解只是「元数据」，运行时不强制校验，但能配合 IDE、 mypy、pyright 做静态检查。Python 3.10+ 可用 | 直接表示联合类型。

```python
from typing import Optional

# 1) 变量注解
count: int = 0
ratio: float = 0.5
title: str = "报告"
enabled: bool = True
print(count, ratio, title, enabled)

# 2) 容器注解（Python 3.9+ 可直接用内置类型做泛型参数）
names: list[str] = ["张三", "李四"]
scores: dict[str, int] = {"张三": 90, "李四": 85}
point: tuple[int, int] = (3, 4)
unique: set[int] = {1, 2, 3}
print(names, scores, point, unique)


# 3) 函数注解：参数与返回值
def average(numbers: list[float]) -> float:
    return sum(numbers) / len(numbers)


print(average([90, 85, 77]))

# 4) 可选值与联合类型
def find_user(user_id: int) -> Optional[str]:
    db = {1: "张三", 2: "李四"}
    return db.get(user_id)


print(find_user(1))
print(find_user(99))

# Python 3.10+ 更简洁的写法：str | None


def parse_int(text: str) -> int | None:
    try:
        return int(text)
    except ValueError:
        return None


print(parse_int("42"))
print(parse_int("abc"))

# 5) 嵌套结构：列表里放字典
students: list[dict[str, int | str]] = [
    {"name": "张三", "score": 90},
    {"name": "李四", "score": 85},
]
for s in students:
    print(s["name"], s["score"])

# 6) 类型别名让复杂注解可读
UserId = int
UserMap = dict[UserId, str]
users: UserMap = {1: "张三", 2: "李四"}
print(users)

# 7) 运行时可读取注解
print(average.__annotations__)
```

运行结果：

```text
0 0.5 报告 True
['张三', '李四'] {'张三': 90, '李四': 85} (3, 4) {1, 2, 3}
84.0
张三
None
42
None
张三 90
李四 85
{1: '张三', 2: '李四'}
{'numbers': list[float], 'return': <class 'float'>}
```

---

## 实例106：dataclass 数据类

**程序分析：**用 dataclass 替代手写 __init__ / __repr__ / __eq__，只描述「有哪些字段」。 @dataclass 会自动根据字段生成 __init__、__repr__、__eq__ 等方法。 它适合「主要是存数据」的类；含大量业务逻辑的类手写更合适。

```python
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
```

运行结果：

```text
Point(x=1, y=2)
相等判断: True | 手写版: True
Student(name='张三', score=90, tags=[])
Student(name='李四', score=0, tags=['插班生'])
b1: [1] | b2: [] (互不影响)
面积: 12
放大 <RATIO>: Rectangle(width=6, height=8) 面积: 48
{'height': 4, 'width': 3}
```

---

## 实例107：dataclass 排序与不可变

**程序分析：**让 dataclass 支持比较排序、禁止修改、并控制哪些字段参与比较。 order=True 会根据字段顺序生成 __lt__/__gt__ 等比较方法； frozen=True 让实例不可变（类似具名元组），还能被哈希、放进集合。

```python
from dataclasses import dataclass, field

# 1) order=True：按字段声明顺序比较
@dataclass(order=True)
class Version:
    major: int
    minor: int
    patch: int


versions = [Version(1, 10, 0), Version(1, 2, 3), Version(2, 0, 0), Version(1, 2, 10)]
for v in sorted(versions):
    print(f'{v.major}.{v.minor}.{v.patch}')

print('最大版本:', max(versions))

# 2) frozen=True：不可变，且可哈希
@dataclass(frozen=True)
class Color:
    r: int
    g: int
    b: int


red = Color(255, 0, 0)
print(red)
print('可哈希:', hash(red) is not None)
print('可放进集合:', len({red, Color(255, 0, 0), Color(0, 255, 0)}))

try:
    red.r = 100
except Exception as e:
    print('修改会报错:', type(e).__name__)


# 3) field(compare=False)：某些字段不参与比较与排序
@dataclass(order=True)
class Task:
    priority: int
    name: str = field(compare=False)      # 名称不参与排序比较
    note: str = field(default='', compare=False)

    def __str__(self):
        return f'[{self.priority}] {self.name}'


tasks = [Task(3, '写文档'), Task(1, '修 bug'), Task(2, '开会')]
print('按优先级排序:')
for t in sorted(tasks):
    print(' ', t)

# 两个优先级相同但名字不同的任务，因为 name 不参与比较，会被判定为相等
print('优先级相同则视为相等:', Task(1, 'A') == Task(1, 'B'))


# 4) 用 field(repr=False) 隐藏敏感字段
@dataclass
class Account:
    user: str
    password: str = field(repr=False)     # repr 里不显示密码
    balance: float = 0.0


acc = Account('zhangsan', 'secret123', 100.0)
print(acc)
```

运行结果：

```text
1.2.3
1.2.10
1.10.0
2.0.0
最大版本: Version(major=2, minor=0, patch=0)
Color(r=255, g=0, b=0)
可哈希: True
可放进集合: 2
修改会报错: FrozenInstanceError
按优先级排序:
  [1] 修 bug
  [2] 开会
  [3] 写文档
优先级相同则视为相等: True
Account(user='zhangsan', balance=100.0)
```

---

## 实例108：Enum 枚举

**程序分析：**用 Enum 定义一组有名字的常量，替代散落的字符串/数字字面量。 枚举成员是单例，比较时用 is 或 ==；IntEnum 可当整数用。 相比用字符串，枚举能避免拼写错误，并让 IDE 补全。

```python
from enum import Enum, IntEnum, auto, unique

# 1) 基础枚举
class Color(Enum):
    RED = 1
    GREEN = 2
    BLUE = 3


print(Color.RED, Color.RED.name, Color.RED.value)

# 2) 按值取成员
print(Color(2))
print(Color['BLUE'])

# 3) 遍历
for c in Color:
    print(c.name, '->', c.value)

# 4) 成员是单例
print(Color.RED is Color.RED)
print(list(Color))

# 5) auto() 自动编号
class Status(Enum):
    PENDING = auto()
    RUNNING = auto()
    DONE = auto()


print([(s.name, s.value) for s in Status])

# 6) IntEnum：可与整数直接比较、参与算术
class HttpCode(IntEnum):
    OK = 200
    NOT_FOUND = 404
    SERVER_ERROR = 500


print(HttpCode.OK == 200)
print(HttpCode.NOT_FOUND + 1)
print(f'状态码 {HttpCode.OK} 表示成功')

# 7) @unique 保证值不重复
try:
    @unique
    class Bad(Enum):
        A = 1
        B = 1
except ValueError as e:
    print('值重复会被拒绝:', e)


# 8) 实用场景：用枚举做分支，比 if code == "running" 更安全
def describe(s: Status) -> str:
    if s is Status.PENDING:
        return '等待中'
    if s is Status.RUNNING:
        return '运行中'
    return '已完成'


print(describe(Status.RUNNING))

# 9) 防止拼写错误：用名字查成员会报明确错误
try:
    Status['RUNNG']
except KeyError as e:
    print('拼错名字会报错:', e)
```

运行结果：

```text
Color.RED RED 1
Color.GREEN
Color.BLUE
RED -> 1
GREEN -> 2
BLUE -> 3
True
[<Color.RED: 1>, <Color.GREEN: 2>, <Color.BLUE: 3>]
[('PENDING', 1), ('RUNNING', 2), ('DONE', 3)]
True
405
状态码 200 表示成功
值重复会被拒绝: duplicate values found in <enum 'Bad'>: B -> A
运行中
拼错名字会报错: 'RUNNG'
```

---

## 实例109：match 模式匹配

**程序分析：**用 match-case（Python 3.10+）替代冗长的 if-elif 链，并理解它与 switch 的区别。 match 不是简单的值比较，而是「模式匹配」： case 后面写的是模式，可以带守卫条件（if），匹配成功才进入分支。 _ 是通配符，等价于 default。

```python
def http_status(code: int) -> str:
    match code:
        case 200:
            return '成功'
        case 301 | 302:
            return '重定向'
        case 404:
            return '未找到'
        case c if 500 <= c < 600:      # 守卫条件：满足额外判断才匹配
            return '服务端错误'
        case _:
            return '未知状态'


for code in (200, 302, 404, 503, 999):
    print(code, '->', http_status(code))


# 匹配类型：不同分支处理不同输入类型
def render(value):
    match value:
        case int() | float():
            return f'数字 {value}'
        case str():
            return f'字符串，长度 {len(value)}'
        case list() as items:
            return f'列表，共 {len(items)} 个元素'
        case None:
            return '空值'
        case _:
            return f'其它类型 {type(value).__name__}'


for v in (42, 3.14, 'hello', [1, 2, 3], None, {'a': 1}):
    print(render(v))


# 匹配多个变量时的注意事项：case 里的名字是「捕获」，会把值绑定上去，
# 所以想匹配常量必须用「点号」形式（如 Color.RED 或 self.X），纯小写名字会变成变量。
def classify(value, threshold):
    match value:
        case 0:
            return '零'
        case x if x > threshold:        # x 捕获了 value
            return f'大于阈值 {threshold}'
        case x:
            return f'不大于阈值（值={x}）'


print(classify(0, 10))
print(classify(15, 10))
print(classify(5, 10))


# 与 if-elif 的对比：逻辑分支多时 match 更清晰
def grade(score: int) -> str:
    match score:
        case s if s >= 90:
            return 'A'
        case s if s >= 75:
            return 'B'
        case s if s >= 60:
            return 'C'
        case _:
            return 'D'


print([grade(s) for s in (95, 80, 62, 30)])
```

运行结果：

```text
200 -> 成功
302 -> 重定向
404 -> 未找到
503 -> 服务端错误
999 -> 未知状态
数字 42
数字 3.14
字符串，长度 5
列表，共 3 个元素
空值
其它类型 dict
零
大于阈值 10
不大于阈值（值=5）
['A', 'B', 'C', 'D']
```

---

## 实例110：match 解构

**程序分析：**用 match 直接拆开列表、字典、对象的内部结构，一步完成「判断 + 取值」。 列表模式 [a, b] 要求长度匹配，[*rest] 可收集剩余； 字典模式只看指定的键，多余键会被忽略； 类模式 ClassName(attr=pattern) 可以按属性匹配。 1) 序列解构

```python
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
```

运行结果：

```text
[0, 0] -> 原点
[5, 0] -> X 轴上的点，x=5
[0, 7] -> Y 轴上的点，y=7
[3, 4] -> 普通点 (3, 4)
[1, 2, 3] -> 其它
空
只有一个元素 9
首元素 1，其余 [2, 3]
新增 10
删除 3
列出全部
未知命令
原点
纵轴上 y=5
横轴上 x=3
(1, 2)
点击 (100, 250)
按键 Enter
```

---

## 实例111：推导式进阶

**程序分析：**掌握嵌套推导式、条件过滤、字典与集合推导，以及它们的等价 for 循环写法。 推导式 = [表达式 for 变量 in 可迭代对象 if 条件]。 多层 for 时「从左到右」对应嵌套循环的外层到内层，容易写反。 1) 基础：列表推导 vs 等价 for 循环

```python
nums = [1, 2, 3, 4, 5, 6]
squares = [n * n for n in nums]
squares_loop = []
for n in nums:
    squares_loop.append(n * n)
print(squares, '==', squares_loop, '->', squares == squares_loop)

# 2) 条件过滤（放在 for 后面，决定「留不留」）
odds = [n for n in nums if n % 2]
print(odds)

# 3) 条件表达式（放在 for 前面，决定「变成什么」）
parity = ['偶' if n % 2 == 0 else '奇' for n in nums]
print(parity)

# 两者可以同时出现
result = [n * 10 if n > 3 else n for n in nums if n != 2]
print(result)

# 4) 嵌套推导：生成乘法表
table = [f'{i}x{j}={i * j}' for i in range(1, 4) for j in range(1, 4)]
print(table)

# 注意顺序：上面等价于
table2 = []
for i in range(1, 4):
    for j in range(1, 4):
        table2.append(f'{i}x{j}={i * j}')
print(table == table2)

# 5) 嵌套列表的展开（二维转一维）
matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
flat = [x for row in matrix for x in row]
print(flat)

# 6) 矩阵转置：注意两层循环的顺序
transposed = [[row[i] for row in matrix] for i in range(3)]
print(transposed)
# 等价于 zip(*matrix) 但得到列表
print([list(t) for t in zip(*matrix)])

# 7) 字典推导
words = ['apple', 'banana', 'cherry']
lengths = {w: len(w) for w in words}
print(lengths)

# 反转字典的键值
flipped = {v: k for k, v in lengths.items()}
print(flipped)

# 8) 集合推导：自动去重
text = "hello world"
letters = {c for c in text if c != ' '}
print(sorted(letters))

# 9) 生成器推导：用圆括号，惰性求值，不占内存
gen = (n * n for n in range(5))
print(gen)
print(list(gen))
```

运行结果：

```text
[1, 4, 9, 16, 25, 36] == [1, 4, 9, 16, 25, 36] -> True
[1, 3, 5]
['奇', '偶', '奇', '偶', '奇', '偶']
[1, 3, 40, 50, 60]
['1x1=1', '1x2=2', '1x3=3', '2x1=2', '2x2=4', '2x3=6', '3x1=3', '3x2=6', '3x3=9']
True
[1, 2, 3, 4, 5, 6, 7, 8, 9]
[[1, 4, 7], [2, 5, 8], [3, 6, 9]]
[[1, 4, 7], [2, 5, 8], [3, 6, 9]]
{'apple': 5, 'banana': 6, 'cherry': 6}
{5: 'apple', 6: 'cherry'}
['d', 'e', 'h', 'l', 'o', 'r', 'w']
<generator object <genexpr> at 0xADDR>
[0, 1, 4, 9, 16]
```

---

## 实例112：生成器表达式与 yield

**程序分析：**理解生成器「按需产出」的机制，对比它与列表在内存占用上的差别，并演示 send 传值。 函数里出现 yield 就变成生成器函数。每次 next() 执行到 yield 就暂停并返回值， 状态（局部变量、执行位置）会保留，下次调用从暂停处继续。 生成器只能遍历一次。

```python
import sys

# 1) 列表 vs 生成器：内存占用差距
N = 100000
list_data = [i * i for i in range(N)]
gen_data = (i * i for i in range(N))
print('列表占用字节:', sys.getsizeof(list_data))
print('生成器占用字节:', sys.getsizeof(gen_data))

# 2) 生成器只能遍历一次
g = (x for x in range(3))
print('第一次:', list(g))
print('第二次:', list(g))

# 3) 手写生成器函数
def countdown(n):
    print('开始倒计时')
    while n > 0:
        yield n
        n -= 1
    print('发射！')


for x in countdown(3):
    print(x)

# 4) 生成器是惰性的：不调用 next 就不执行
def lazy_demo():
    print('这行只有在被迭代时才打印')
    yield 1


gen = lazy_demo()
print('创建生成器，此时还没有执行函数体')
next(gen)

# 5) send 传值：yield 表达式本身可以接收外部发来的值
def accumulator():
    total = 0
    while True:
        value = yield total      # 收到值后累加，并把总数 yield 出去
        if value is None:
            break
        total += value


acc = accumulator()
print('启动:', next(acc))        # 先推进到第一个 yield
print('加 10:', acc.send(10))
print('加 20:', acc.send(20))
print('加 5:', acc.send(5))

# 6) 真实用途：处理大文件时不必一次读入
def read_large_file(lines):
    """模拟逐行读取大文件：一次只在内存里保留一行。"""
    for line in lines:
        if line.strip():
            yield line.strip()


fake_file = ['第一行\n', '\n', '第三行\n', '  第四行  \n']
for line in read_large_file(fake_file):
    print('读到:', line)

# 7) yield from：委托给另一个生成器
def chain_gen():
    yield from [1, 2]
    yield from (3, 4)


print(list(chain_gen()))
```

运行结果：

```text
列表占用字节: 800984
生成器占用字节: 200
第一次: [0, 1, 2]
第二次: []
开始倒计时
3
2
1
发射！
创建生成器，此时还没有执行函数体
这行只有在被迭代时才打印
启动: 0
加 10: 10
加 20: 30
加 5: 35
读到: 第一行
读到: 第三行
读到: 第四行
[1, 2, 3, 4]
```

---

## 实例113：生成器流水线

**程序分析：**把多个生成器串成流水线，像 Unix 管道一样逐条处理数据，全程不把数据集整体加载进内存。 每个生成器只负责一件事，用 for 串起来即可。 这种写法的内存占用是常数级，可以处理远大于内存的数据。 模拟一份日志文件（真实场景是 open(file)）

```python
raw_lines = [
    '2026-01-15 10:01:02 INFO  user=alice action=login',
    '2026-01-15 10:02:11 ERROR user=bob action=pay msg=timeout',
    '',
    '2026-01-15 10:03:45 INFO  user=alice action=logout',
    '2026-01-15 10:04:02 ERROR user=alice action=pay msg=declined',
    '这是一行格式不对的脏数据',
    '2026-01-15 10:05:30 WARN  user=carol action=retry',
]


# ---- 流水线第 1 级：过滤空行 ----
def non_empty(lines):
    for line in lines:
        if line.strip():
            yield line


# ---- 第 2 级：解析成字典，解析失败的丢掉 ----
def parse(lines):
    for line in lines:
        parts = line.split()
        if len(parts) < 4:
            continue                      # 脏数据，跳过
        yield {
            'date': parts[0],
            'time': parts[1],
            'level': parts[2],
            'detail': ' '.join(parts[3:]),
        }


# ---- 第 3 级：只保留指定级别 ----
def filter_level(records, *levels):
    wanted = set(levels)
    for r in records:
        if r['level'] in wanted:
            yield r


# ---- 第 4 级：提取用户名 ----
def extract_user(records):
    for r in records:
        user = 'unknown'
        for part in r['detail'].split():
            if part.startswith('user='):
                user = part.split('=')[1]
        yield user


# ---- 组装流水线 ----
pipeline = extract_user(
    filter_level(
        parse(non_empty(raw_lines)),
        'ERROR',
    )
)

# 逐条消费，全部处理完也只占用一个元素的内存
print('出错的用户名:')
for user in pipeline:
    print(' ', user)


# ---- 对比：不用流水线的写法会把所有中间结果都建出来 ----
def pipeline_pythonic(lines):
    """同样逻辑，用生成器表达式写更紧凑。"""
    parsed = (line.split() for line in lines if line.strip() and len(line.split()) >= 4)
    errors = (p for p in parsed if p[2] == 'ERROR')
    return [next(x.split('=')[1] for x in p[3:] if x.startswith('user=')) for p in errors]


print('等价写法结果:', pipeline_pythonic(raw_lines))


# ---- 实战技巧：用 itertools.tee 复制一个生成器 ----
from itertools import tee

src = (x for x in range(5))
a, b = tee(src)
print('tee 副本1:', list(a))
print('tee 副本2:', list(b))
```

运行结果：

```text
出错的用户名:
  bob
  alice
等价写法结果: ['bob', 'alice']
tee 副本1: [0, 1, 2, 3, 4]
tee 副本2: [0, 1, 2, 3, 4]
```

---

## 实例114：装饰器基础

**程序分析：**写一个最简装饰器，在不修改原函数代码的前提下增加功能，并保留原函数的元信息。 装饰器本质是「接收函数、返回新函数」的高阶函数。 @deco 相当于 func = deco(func)。 必须用 functools.wraps 保留原函数的名字、文档字符串等。

```python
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
```

运行结果：

```text
[调用] add(args=(1, 2), kwargs={})
[返回] 3
3
函数名仍是: add
文档字符串仍是: 两数相加。
slow_sum 耗时 <TIME>
结果: 499999500000
不用 wraps: wrapper | 文档: None
用 wraps  : add | 文档: 两数相加。
**HELLO**
```

---

## 实例115：带参数的装饰器

**程序分析：**写一个可以接收参数的装饰器，例如 @retry(times=3, delay=0)。 带参数的装饰器需要「三层嵌套」： 最外层接收装饰器参数并返回真正的装饰器； 中间层接收函数并返回包装函数； 最内层执行实际逻辑。 所以 @retry(times=3) 是先调用 retry(times=3) 得到装饰器，再装饰函数。

```python
import functools
import time

# 1) 三层结构的带参装饰器
def repeat(times=2, sep=' '):
    """把函数结果重复拼接 times 次。"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            results = [str(func(*args, **kwargs)) for _ in range(times)]
            return sep.join(results)
        return wrapper
    return decorator


@repeat(times=3, sep='|')
def hello():
    return 'Hi'


print(hello())

# 2) 实战：失败自动重试
call_count = {'n': 0}


def retry(times=3, delay=0.0, exceptions=(Exception,)):
    """失败后自动重试，最多 times 次。"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_error = e
                    print(f'  第 {attempt} 次失败: {e}')
                    if delay:
                        time.sleep(delay)
            raise last_error
        return wrapper
    return decorator


@retry(times=3)
def unstable():
    """模拟一个前两次失败、第三次成功的接口。"""
    call_count['n'] += 1
    if call_count['n'] < 3:
        raise ConnectionError('网络抖动')
    return '成功'


print('最终结果:', unstable())
print('实际调用次数:', call_count['n'])

# 3) 重试次数耗尽后会抛出最后的异常
@retry(times=2)
def always_fail():
    raise ValueError('永远失败')


try:
    always_fail()
except ValueError as e:
    print('重试耗尽后抛出:', e)

# 4) 装饰器能否不加括号直接用？用「可选参数」技巧可以兼顾
def flexible(func=None, *, times=2):
    """既支持 @flexible 也支持 @flexible(times=3)。"""
    def decorator(f):
        @functools.wraps(f)
        def wrapper(*a, **kw):
            return ' / '.join(str(f(*a, **kw)) for _ in range(times))
        return wrapper

    if func is None:
        return decorator        # 带参数调用：@flexible(times=3)
    return decorator(func)      # 不带参数：@flexible


@flexible
def v1():
    return 'A'


@flexible(times=3)
def v2():
    return 'B'


print('无参装饰:', v1())
print('带参装饰:', v2())
```

运行结果：

```text
Hi|Hi|Hi
  第 1 次失败: 网络抖动
  第 2 次失败: 网络抖动
最终结果: 成功
实际调用次数: 3
  第 1 次失败: 永远失败
  第 2 次失败: 永远失败
重试耗尽后抛出: 永远失败
无参装饰: A / A
带参装饰: B / B / B
```

---

## 实例116：functools.lru_cache

**程序分析：**用 lru_cache 缓存函数结果，把指数级的递归降为线性，并观察缓存命中情况。 lru_cache 以参数为键缓存返回值（要求参数可哈希）。 适合「纯函数 + 重复调用」的场景，如递归、配置读取。 注意：缓存会占内存，maxsize 不是 None 时按 LRU 淘汰。

```python
import functools
import time

# 1) 不加缓存：递归斐波那契是 O(2^n)，n=32 就很慢
def fib_slow(n):
    return n if n < 2 else fib_slow(n - 1) + fib_slow(n - 2)


# 2) 加缓存：每个 n 只算一次，O(n)
@functools.lru_cache(maxsize=None)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)


start = time.perf_counter()
print('fib_slow(25) =', fib_slow(25), f'耗时 {(time.perf_counter() - start) * 1000:.1f} ms')

start = time.perf_counter()
print('fib(100)     =', fib(100), f'耗时 {(time.perf_counter() - start) * 1000:.2f} ms')

# 3) 查看缓存统计
# 注意：cache_info 由装饰后的 fib 自己提供，不需要再套一层 lru_cache
info = fib.cache_info()
print('缓存命中/未命中:', info)
print('缓存命中率: %.1f%%' % (info.hits / (info.hits + info.misses) * 100))

# 4) maxsize 的作用：限制缓存条目数，超出按「最近最少使用」淘汰
@functools.lru_cache(maxsize=3)
def square(n):
    print(f'  实际计算 {n}')
    return n * n


# 依次访问 1,2,3,1,4,2：
#   1,2,3 各计算一次填满缓存
#   再访问 1 -> 命中，1 变为最近使用
#   访问 4 -> 缓存已满，淘汰最久未用的 2
#   访问 2 -> 已被淘汰，重新计算
for n in (1, 2, 3, 1, 4, 2):
    print(f'square({n}) = {square(n)}')
print('maxsize=3 的统计:', square.cache_info())

# 5) 手动清空缓存（数据变化时必须清，否则会读到旧结果）
fib.cache_clear()
print('清空后:', fib.cache_info())

# 6) 另一种写法：先定义后装饰
@functools.cache        # Python 3.9+ 的简写，等价于 lru_cache(maxsize=None)
def factorial(n):
    return 1 if n <= 1 else n * factorial(n - 1)


print('10! =', factorial(10))

# 7) 注意：不可哈希的参数（如列表）不能直接缓存
@functools.cache
def sum_tuple(t):
    return sum(t)


print('传元组可以:', sum_tuple((1, 2, 3)))
try:
    sum_tuple([1, 2, 3])
except TypeError as e:
    print('传列表会报错:', e)
```

运行结果：

```text
fib_slow(25) = 75025 耗时 <TIME>
fib(100) = 354224848179261915075 耗时 <TIME>
缓存命中/未命中: CacheInfo(hits=98, misses=101, maxsize=None, currsize=101)
缓存命中率: 49.2%
  实际计算 1
square(1) = 1
  实际计算 2
square(2) = 4
  实际计算 3
square(3) = 9
square(1) = 1
  实际计算 4
square(4) = 16
  实际计算 2
square(2) = 4
maxsize=3 的统计: CacheInfo(hits=1, misses=5, maxsize=3, currsize=3)
清空后: CacheInfo(hits=0, misses=0, maxsize=None, currsize=0)
10! = 3628800
传元组可以: 6
传列表会报错: unhashable type: 'list'
```

---

## 实例117：functools.partial

**程序分析：**用 partial 固定函数的部分参数，生成一个新函数，常用于回调、map 批量处理。 partial(func, *args, **kwargs) 返回一个「预填了部分参数」的可调用对象。 调用时新传入的参数会追加在后面，或覆盖已固定的关键字参数。

```python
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
```

运行结果：

```text
3 的平方: 9
3 的立方: 27
二进制解析: [10, 15, 25]
十进制解析: [10, 20, 30]
你好, 张三!
你好, 李四!
A | B | C <完>
[{'age': 25, 'name': '李四'}, {'age': 30, 'name': '张三'}]
原函数: power | 固定参数: () {'exponent': 2}
5 的两倍: 10
5 的三倍: 15
```

---

## 实例118：上下文管理器 with

**程序分析：**自定义一个类，让它支持 with 语句，保证资源用完一定被释放（即使发生异常）。 with 语句会调用 __enter__ 获取资源，退出时调用 __exit__ 释放。 __exit__ 收到三个参数（异常类型、值、回溯），返回 True 表示「吞掉异常」， 返回 False 或 None 则异常继续向外传播。 1) 基础：用一个模拟的连接对象

```python
class FakeConnection:
    def __init__(self, name):
        self.name = name
        self.closed = False

    def __enter__(self):
        print(f'[打开] {self.name}')
        return self                  # __enter__ 的返回值绑定到 as 后面的变量

    def __exit__(self, exc_type, exc_value, traceback):
        self.closed = True
        print(f'[关闭] {self.name}')
        if exc_type:
            print(f'  退出时捕获到异常: {exc_value}')
        return False                 # 返回 False：异常继续向外抛

    def query(self, sql):
        if self.closed:
            raise RuntimeError('连接已关闭')
        return f'执行 {sql} 的结果'


with FakeConnection('连接A') as conn:
    print(conn.query('SELECT 1'))
print('with 结束后状态:', conn.closed)

# 2) 异常时也会释放资源
try:
    with FakeConnection('连接B'):
        raise ValueError('业务出错了')
except ValueError as e:
    print('外层捕获:', e)

# 3) 对比不用 with 的写法：容易漏掉关闭
conn_c = FakeConnection('连接C')
conn_c.query('SELECT 2')
# 如果中间出错，连接就不会关闭 —— 这正是 with 要解决的问题
conn_c.__exit__(None, None, None)

# 4) 返回 True 会吞掉异常（谨慎使用）
class Suppress:
    def __enter__(self):
        print('[进入]')

    def __exit__(self, exc_type, exc_value, traceback):
        print('[退出] 异常被吞掉')
        return True                  # 吞掉异常


with Suppress():
    raise RuntimeError('这个异常不会传播出来')
print('程序继续往下走')

# 5) 同时管理多个资源
with FakeConnection('连接D') as c1, FakeConnection('连接E') as c2:
    print(c1.query('SELECT 3'), '|', c2.query('SELECT 4'))

# 6) __enter__ 不返回 self 的常见情形（返回文件对象等），as 拿到的是返回值
class Collector:
    def __enter__(self):
        self.items = []
        return self.items            # 返回列表而不是自身

    def __exit__(self, *args):
        print('共收集:', len(self.items))


with Collector() as items:
    items.append(1)
    items.append(2)
```

运行结果：

```text
[打开] 连接A
执行 SELECT 1 的结果
[关闭] 连接A
with 结束后状态: True
[打开] 连接B
[关闭] 连接B
  退出时捕获到异常: 业务出错了
外层捕获: 业务出错了
[关闭] 连接C
[进入]
[退出] 异常被吞掉
程序继续往下走
[打开] 连接D
[打开] 连接E
执行 SELECT 3 的结果 | 执行 SELECT 4 的结果
[关闭] 连接E
[关闭] 连接D
共收集: 2
```

---

## 实例119：contextlib 简化写法

**程序分析：**用 contextlib 把函数变成上下文管理器，并掌握 suppress、redirect_stdout 等现成工具。 写一个完整类（__enter__/__exit__）略繁琐， @contextmanager 只要一个带 yield 的函数即可： yield 之前相当于 __enter__，之后相当于 __exit__。

```python
import contextlib
import io
import time

# 1) @contextmanager：最常用的简化写法
@contextlib.contextmanager
def timer(name):
    start = time.perf_counter()
    try:
        yield                        # 此处暂停，把控制权交给 with 块
    finally:
        cost = time.perf_counter() - start
        print(f'{name} 耗时 {cost * 1000:.2f} ms')


with timer('计算任务'):
    total = sum(i * i for i in range(100000))
print('结果:', total)

# 2) yield 一个值，供 as 使用
@contextlib.contextmanager
def open_record(title):
    record = {'title': title, 'items': []}
    print(f'[打开] {title}')
    try:
        yield record
    finally:
        print(f'[关闭] {title}，共 {len(record["items"])} 条')


with open_record('销售记录') as rec:
    rec['items'].append('订单1')
    rec['items'].append('订单2')

# 3) 异常处理：with 块内出错也能收到
@contextlib.contextmanager
def safe_zone():
    try:
        yield
    except ValueError as e:
        print('已处理异常:', e)
        # 这里不重新 raise，相当于吞掉异常


with safe_zone():
    raise ValueError('数值不合法')
print('safe_zone 之后继续执行')

# 4) contextlib.suppress：忽略指定异常，比 try-except-pass 更清晰
with contextlib.suppress(FileNotFoundError):
    open('不存在的文件.txt')
print('suppress 忽略了文件不存在的错误')

# 5) contextlib.redirect_stdout：临时改变 print 的输出目标
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    print('这句话被重定向了')
print('捕获到的内容:', buf.getvalue().strip())

# 6) contextlib.closing：给只有 close() 没有 with 的对象补上 with 支持
class LegacyResource:
    def __init__(self):
        self.opened = True

    def close(self):
        self.opened = False
        print('资源已关闭')


res = LegacyResource()
with contextlib.closing(res):
    print('使用中, opened =', res.opened)
print('退出后, opened =', res.opened)

# 7) ExitStack：动态管理数量不定的资源（如批量打开文件）
with contextlib.ExitStack() as stack:
    resources = [stack.enter_context(contextlib.closing(LegacyResource()))
                 for _ in range(3)]
    print('同时打开了', len(resources), '个资源')
print('全部已释放')
```

运行结果：

```text
计算任务 耗时 <TIME>
结果: 333328333350000
[打开] 销售记录
[关闭] 销售记录，共 2 条
已处理异常: 数值不合法
safe_zone 之后继续执行
suppress 忽略了文件不存在的错误
捕获到的内容: 这句话被重定向了
使用中, opened = True
资源已关闭
退出后, opened = False
同时打开了 3 个资源
资源已关闭
资源已关闭
资源已关闭
全部已释放
```

---

## 实例120：异常处理进阶

**程序分析：**掌握 try/except/else/finally 四个分支各自的执行时机，以及自定义异常与异常链。 else 在「没有异常」时执行，finally 无论如何都执行。 raise ... from ... 保留原始异常，便于排查；否则会丢失现场。 1) 四个分支的执行顺序

```python
def divide(a, b):
    try:
        result = a / b
    except ZeroDivisionError:
        print('  分支: except（除零）')
        return None
    except TypeError as e:
        print(f'  分支: except（类型错误: {e}）')
        return None
    else:
        print('  分支: else（没有异常才执行）')
        return result
    finally:
        print('  分支: finally（无论成功失败都执行）')


print('4/2 =', divide(4, 2))
print('1/0 =', divide(1, 0))
print("1/'a' =", divide(1, 'a'))

# 2) 多个异常合并捕获
def parse(value):
    try:
        return int(value)
    except (TypeError, ValueError) as e:
        return f'解析失败: {type(e).__name__}'


print(parse('42'))
print(parse('abc'))
print(parse(None))

# 3) 自定义异常：给业务错误一个明确的类型
class AppError(Exception):
    """所有业务异常的基类。"""


class ValidationError(AppError):
    def __init__(self, field, message):
        self.field = field
        self.message = message
        super().__init__(f'{field}: {message}')


def validate_age(age):
    if not isinstance(age, int):
        raise ValidationError('age', '必须是整数')
    if age < 0 or age > 150:
        raise ValidationError('age', '范围应在 0~150')
    return age


for value in (30, -1, 'abc'):
    try:
        validate_age(value)
        print(f'{value!r} 校验通过')
    except ValidationError as e:
        print(f'{value!r} 校验失败 -> {e} (字段={e.field})')

# 4) 只捕获预期的异常，不要写裸 except
try:
    validate_age(-5)
except AppError:
    print('用基类 AppError 捕获所有业务异常')

# 5) 异常链 raise ... from ...：保留原始现场
class ConfigError(AppError):
    pass


def load_config(text):
    try:
        return int(text)
    except ValueError as e:
        raise ConfigError('配置项必须是数字') from e


try:
    load_config('abc')
except ConfigError as e:
    print('外层异常:', e)
    print('原因:', type(e.__cause__).__name__, e.__cause__)

# 6) 异常信息里附带结构化数据
class ApiError(AppError):
    def __init__(self, code, detail):
        self.code = code
        self.detail = detail
        super().__init__(f'[{code}] {detail}')


try:
    raise ApiError(404, '资源不存在')
except ApiError as e:
    print(e.code, e.detail, '| 字符串形式:', e)
```

运行结果：

```text
  分支: else（没有异常才执行）
  分支: finally（无论成功失败都执行）
4/2 = 2.0
  分支: except（除零）
  分支: finally（无论成功失败都执行）
1/0 = None
  分支: except（类型错误: unsupported operand type(s) for /: 'int' and 'str'）
  分支: finally（无论成功失败都执行）
1/'a' = None
42
解析失败: ValueError
解析失败: TypeError
30 校验通过
-1 校验失败 -> age: 范围应在 0~150 (字段=age)
'abc' 校验失败 -> age: 必须是整数 (字段=age)
用基类 AppError 捕获所有业务异常
外层异常: 配置项必须是数字
原因: ValueError invalid literal for int() with base 10: 'abc'
404 资源不存在 | 字符串形式: [404] 资源不存在
```

---

## 实例121：assert 与 __debug__

**程序分析：**理解 assert 的真实用途（开发期自检，而非输入校验），以及 python -O 会移除断言这个坑。 assert 语句会被编译成「如果条件为假就抛 AssertionError」。 用 python -O 运行时，所有 assert 会被整体删除——所以不能用它检查 那些「必须执行」的逻辑（比如权限校验、参数验证）。

```python
print('__debug__ =', __debug__)
print('（用 python -O xxx.py 运行时这里会是 False）')

# 1) 正确用途：确认「不可能发生」的内部状态
def average(numbers):
    assert len(numbers) > 0, '内部约定：调用方必须保证列表非空'
    return sum(numbers) / len(numbers)


print('平均值:', average([1, 2, 3]))

try:
    average([])
except AssertionError as e:
    print('断言失败:', e)

# 2) 错误用途：用 assert 校验用户输入（-O 下会被移除！）
def bad_validate(age):
    assert age >= 0, '年龄不能为负'      # 危险写法
    return age


# 正确做法：显式抛异常
def good_validate(age):
    if age < 0:
        raise ValueError('年龄不能为负')
    return age


for fn in (bad_validate, good_validate):
    try:
        fn(-1)
    except (AssertionError, ValueError) as e:
        print(f'{fn.__name__}(-1) -> {type(e).__name__}: {e}')

# 3) 断言里不要写有副作用的代码
calls = {'n': 0}


def next_id():
    calls['n'] += 1
    return calls['n']


# 反面教材：-O 模式下 next_id() 根本不会被调用，导致计数错乱
def risky():
    assert next_id() > 0
    return calls['n']


risky()
print('有副作用时调用次数:', calls['n'])

# 4) 用断言做「不可能分支」的标记，帮助静态检查器缩小类型范围
def find_user(users, uid):
    for u in users:
        if u['id'] == uid:
            return u
    assert False, f'前置条件不满足：用户 {uid} 一定存在'


users = [{'id': 1, 'name': '张三'}]
print(find_user(users, 1))

# 5) 测试里 assert 才是主角（pytest 也基于它）
assert average([2, 4]) == 3
print('测试断言通过')
```

运行结果：

```text
__debug__ = True
（用 python -O xxx.py 运行时这里会是 False）
平均值: 2.0
断言失败: 内部约定：调用方必须保证列表非空
bad_validate(-1) -> AssertionError: 年龄不能为负
good_validate(-1) -> ValueError: 年龄不能为负
有副作用时调用次数: 1
{'id': 1, 'name': '张三'}
测试断言通过
```

---

## 实例122：字符串方法进阶

**程序分析：**掌握实际项目里高频但少见的字符串方法：translate、maketrans、casefold、removeprefix 等。 这些方法都是「返回新字符串」，不会修改原对象（字符串不可变）。 removeprefix/removesuffix 是 Python 3.9+ 新增，比切片更安全。 1) translate + maketrans：批量字符替换 / 删除

```python
table = str.maketrans('abc', 'xyz')          # a->x, b->y, c->z
print('abcabc'.translate(table))

# 第三个参数是「要删除的字符」
table2 = str.maketrans('abc', 'xyz', ' ')
print('a b c abc'.translate(table2))

# 实战：把中文标点换成英文标点
punct = str.maketrans('，。！？；：', ',.!?;:')
print('你好，世界。'.translate(punct))

# 2) casefold：比 lower 更彻底的大小写折叠（适合比较，而非展示）
a = 'Straße'
b = 'STRASSE'
print('lower 比较:', a.lower() == b.lower())
print('casefold 比较:', a.casefold() == b.casefold())

# 3) removeprefix / removesuffix（3.9+），比切片安全
url = 'https://example.com/path'
print(url.removeprefix('https://'))
print(url.removeprefix('http://'))          # 不匹配时原样返回，不会误删

filename = 'report.csv'
print(filename.removesuffix('.csv'))

# 对比切片写法：如果前缀长度估错就会截错
print('切片写法:', url[len('https://'):])

# 4) startswith / endswith 支持元组
for name in ('a.png', 'b.jpg', 'c.txt'):
    print(name, '是图片' if name.endswith(('.png', '.jpg')) else '不是图片')

# 5) partition / rpartition：按分隔符切成三段
line = 'key=value=extra'
print(line.partition('='))
print(line.rpartition('='))

# 6) split 的 maxsplit 与 rsplit
print('a,b,c,d'.split(',', 2))
print('a,b,c,d'.rsplit(',', 2))

# 7) 对齐与填充
print('标题'.center(20, '='))
print('左侧'.ljust(10, '.'), '|')
print('右侧'.rjust(10, '.'), '|')
print('补零:', '42'.zfill(5))

# 8) 判断类方法
samples = ['abc123', 'ABC', '123', '   ', 'a b']
for s in samples:
    print(repr(s),
          'isalnum=', s.isalnum(),
          'isalpha=', s.isalpha(),
          'isdigit=', s.isdigit(),
          'isspace=', s.isspace())
```

运行结果：

```text
xyzxyz
xyzxyz
你好,世界.
lower 比较: False
casefold 比较: True
example.com/path
https://example.com/path
report
切片写法: example.com/path
a.png 是图片
b.jpg 是图片
c.txt 不是图片
('key', '=', 'value=extra')
('key=value', '=', 'extra')
['a', 'b', 'c,d']
['a,b', 'c', 'd']
=========标题=========
左侧........ |
........右侧 |
补零: 00042
'abc123' isalnum= True isalpha= False isdigit= False isspace= False
'ABC' isalnum= True isalpha= True isdigit= False isspace= False
'123' isalnum= True isalpha= False isdigit= True isspace= False
'   ' isalnum= False isalpha= False isdigit= False isspace= True
'a b' isalnum= False isalpha= False isdigit= False isspace= False
```

---

## 实例123：格式化规范 format spec

**程序分析：**深入 format 的格式规范，实现自定义对象的格式化、以及日期/容器的格式化。 format(value, spec) 会优先调用 value.__format__(spec)。 给自定义类实现 __format__，就能支持 f'{obj:xxx}' 这种语法。

```python
import datetime


# 1) 数字格式规范速查
value = 1234.5678
print(f'{value:.2f}')          # 保留 2 位小数
print(f'{value:,.2f}')         # 千分位 + 2 位小数
print(f'{value:>15,.2f}')      # 右对齐，宽度 15
print(f'{value:e}')            # 科学计数法
print(f'{value:g}')            # 自动选择定点或科学计数
print(f'{0.5:%}')              # 百分比
print(f'{255:#x}')             # 十六进制带前缀
print(f'{255:#b}')             # 二进制带前缀
print(f'{255:o}')              # 八进制

# 2) 自定义 __format__
class Money:
    def __init__(self, amount, currency='CNY'):
        self.amount = amount
        self.currency = currency

    def __format__(self, spec):
        if spec == 'short':                 # 简写：万 / 亿
            if self.amount >= 1e8:
                return f'{self.amount / 1e8:.2f}亿'
            if self.amount >= 1e4:
                return f'{self.amount / 1e4:.2f}万'
            return f'{self.amount:.2f}'
        if spec == 'code':
            return f'{self.currency} {self.amount:,.2f}'
        # 其它格式规范交给默认行为（空 spec 用 str）
        return f'{self.amount:,.2f}'


m = Money(123456789)
print(f'简短: {m:short}')
print(f'完整: {m:code}')
print(f'默认: {m}')

# 3) datetime 的格式化：两种风格
now = datetime.datetime(2026, 12, 7, 14, 30, 5)
print(f'{now:%Y-%m-%d}')               # f-string 里直接用 strftime 语法
print(now.strftime('%Y年%m月%d日 %H:%M:%S'))
print(f'{now:%Y-%m-%d %A}')

# 4) 容器的格式化：对齐表格
rows = [('姓名', '分数'), ('张三', 90), ('李四', 100), ('王五', 85)]
widths = [max(len(str(r[i])) for r in rows) for i in range(2)]
for a, b in rows:
    print(f'{str(a):<{widths[0] + 2}}|{str(b):>{widths[1]}}')

# 5) 用 format_map 做模板替换
template = '{name} 今年 {age} 岁，来自 {city}'
print(template.format_map({'name': '张三', 'age': 30, 'city': '杭州'}))

# 6) 嵌套格式规范：宽度和精度都能是变量
width, prec = 10, 3
print(f'|{3.14159265:{width}.{prec}f}|')
```

运行结果：

```text
1234.57
1,234.57
       1,234.57
1.234568e+03
1234.57
50.000000%
0xff
0b11111111
377
简短: 1.23亿
完整: CNY 123,456,789.00
默认: 123,456,789.00
2026-12-07
2026年12月07日 14:30:05
2026-12-07 Monday
姓名  | 分数
张三  | 90
李四  |100
王五  | 85
张三 今年 30 岁，来自 杭州
| <FLOAT>|
```

---

## 实例124：属性 property

**程序分析：**用 property 把方法伪装成属性访问，实现「读取时计算、赋值时校验」。 property 让调用方写 obj.area 而不是 obj.area()， 同时保留计算或校验的能力。@cached_property（3.8+）还能缓存第一次的结果。

```python
from functools import cached_property

# 1) 基础：只读属性
class Circle:
    def __init__(self, radius):
        self._radius = radius

    @property
    def area(self):
        """半径改变后，面积会自动重算，不需要手动同步。"""
        return 3.14159 * self._radius ** 2


c = Circle(2)
print('半径 2 的面积:', round(c.area, 4))
c._radius = 4
print('半径 4 的面积:', round(c.area, 4))
print('（访问方式写成 c.area，不是 c.area()）')

# 2) getter + setter：赋值时校验
class Temperature:
    def __init__(self, celsius=0):
        self.celsius = celsius            # 这里会走 setter

    @property
    def celsius(self):
        return self._celsius

    @celsius.setter
    def celsius(self, value):
        if value < -273.15:
            raise ValueError('低于绝对零度')
        self._celsius = value

    @property
    def fahrenheit(self):
        return self._celsius * 9 / 5 + 32

    @fahrenheit.setter
    def fahrenheit(self, value):
        self.celsius = (value - 32) * 5 / 9


t = Temperature(25)
print(f'{t.celsius}°C = {t.fahrenheit}°F')
t.fahrenheit = 212
print(f'设置华氏 212 后: {t.celsius}°C')

try:
    t.celsius = -300
except ValueError as e:
    print('校验生效:', e)

# 3) deleter：控制删除行为
class Config:
    def __init__(self):
        self._data = {'debug': True}

    @property
    def debug(self):
        return self._data.get('debug', False)

    @debug.setter
    def debug(self, value):
        self._data['debug'] = bool(value)

    @debug.deleter
    def debug(self):
        print('  删除 debug 配置，恢复默认')
        self._data.pop('debug', None)


cfg = Config()
print('初始:', cfg.debug)
del cfg.debug
print('删除后（取默认值）:', cfg.debug)

# 4) cached_property：只计算一次
class Dataset:
    def __init__(self, numbers):
        self.numbers = numbers
        self.compute_count = 0

    @cached_property
    def total(self):
        self.compute_count += 1
        return sum(self.numbers)


ds = Dataset([1, 2, 3, 4, 5])
print('第一次:', ds.total, '计算次数:', ds.compute_count)
print('第二次:', ds.total, '计算次数:', ds.compute_count, '（命中缓存）')

# 注意：cached_property 要求类没有定义 __slots__，且缓存后修改数据不会自动失效
ds.numbers.append(100)
print('修改数据后仍是旧值:', ds.total)
```

运行结果：

```text
半径 2 的面积: 12.5664
半径 4 的面积: 50.2654
（访问方式写成 c.area，不是 c.area()）
25°C = 77.0°F
设置华氏 212 后: 100.0°C
校验生效: 低于绝对零度
初始: True
  删除 debug 配置，恢复默认
删除后（取默认值）: False
第一次: 15 计算次数: 1
第二次: 15 计算次数: 1 （命中缓存）
修改数据后仍是旧值: 15
```

---

## 实例125：类方法与静态方法

**程序分析：**分清实例方法、类方法（classmethod）、静态方法（staticmethod）三者的区别与适用场景。 实例方法第一个参数是 self（实例）； 类方法第一个参数是 cls（类本身），可通过类名直接调用； 静态方法没有约定参数，就是个「挂在类命名空间下的普通函数」。

```python
class Temperature:
    unit = 'C'

    def __init__(self, celsius):
        self.celsius = celsius

    # 实例方法：需要访问实例数据
    def to_fahrenheit(self):
        return self.celsius * 9 / 5 + 32

    # 类方法：最经典的用途是「替代构造函数」
    @classmethod
    def from_fahrenheit(cls, f):
        """用华氏温度创建实例。"""
        return cls((f - 32) * 5 / 9)

    @classmethod
    def from_kelvin(cls, k):
        return cls(k - 273.15)

    # 类方法也能读写类变量，且会被子类继承时自动指向子类
    @classmethod
    def describe_unit(cls):
        return f'当前单位: {cls.unit}'

    # 静态方法：与类相关但不需要 self / cls
    @staticmethod
    def is_valid(celsius):
        return -273.15 <= celsius <= 1000


t1 = Temperature(25)
t2 = Temperature.from_fahrenheit(212)
t3 = Temperature.from_kelvin(300)
print(f'{t1.celsius}°C, {t2.celsius:.2f}°C, {t3.celsius:.2f}°C')
print(Temperature.describe_unit())
print('100 是否合法:', Temperature.is_valid(100))
print('-500 是否合法:', Temperature.is_valid(-500))


# 1) 类方法的继承特性：cls 会指向实际调用的子类
class Fahrenheit(Temperature):
    unit = 'F'

    def to_fahrenheit(self):
        return self.celsius


son = Fahrenheit.from_kelvin(300)
print('子类调用类方法返回的类型:', type(son).__name__)
print('子类调用 describe_unit:', Fahrenheit.describe_unit(), '(自动指向子类)')
print('父类调用 describe_unit:', Temperature.describe_unit())


# 2) 单例模式：类方法实现
class Singleton:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance


a, b = Singleton(), Singleton()
print('两次创建是同一对象:', a is b)


# 3) 三种方法的调用方式对比
class Demo:
    def instance_method(self):
        return 'instance'

    @classmethod
    def class_method(cls):
        return f'class -> {cls.__name__}'

    @staticmethod
    def static_method():
        return 'static'


d = Demo()
print('实例调用实例方法:', d.instance_method())
print('类调用类方法:', Demo.class_method())
print('实例调用类方法:', d.class_method())
print('类调用静态方法:', Demo.static_method())
print('实例调用静态方法:', d.static_method())

# 4) 静态方法本质就是普通函数，可以单独取出来用
f = Demo.static_method
print('取出后直接调用:', f())

# 5) 什么时候用哪个
#   - 需要访问 self 的数据          -> 实例方法
#   - 需要造对象 / 访问类变量        -> 类方法（工厂模式首选）
#   - 逻辑相关但不需要类或实例状态   -> 静态方法
```

运行结果：

```text
25°C, 100.00°C, 26.85°C
当前单位: C
100 是否合法: True
-500 是否合法: False
子类调用类方法返回的类型: Fahrenheit
子类调用 describe_unit: 当前单位: F (自动指向子类)
父类调用 describe_unit: 当前单位: C
两次创建是同一对象: True
实例调用实例方法: instance
类调用类方法: class -> Demo
实例调用类方法: class -> Demo
类调用静态方法: static
实例调用静态方法: static
取出后直接调用: static
```

---
