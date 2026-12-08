# 实例107：dataclass 排序与不可变
#
# 题目：让 dataclass 支持比较排序、禁止修改、并控制哪些字段参与比较。
#
# 程序分析：order=True 会根据字段顺序生成 __lt__/__gt__ 等比较方法；
#           frozen=True 让实例不可变（类似具名元组），还能被哈希、放进集合。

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
