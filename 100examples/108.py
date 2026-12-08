# 实例108：Enum 枚举
#
# 题目：用 Enum 定义一组有名字的常量，替代散落的字符串/数字字面量。
#
# 程序分析：枚举成员是单例，比较时用 is 或 ==；IntEnum 可当整数用。
#           相比用字符串，枚举能避免拼写错误，并让 IDE 补全。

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
