# 实例105：类型注解基础
#
# 题目：给变量、函数、容器加上类型注解，并用 typing 表达可选值、联合类型与嵌套结构。
#
# 程序分析：Python 的注解只是「元数据」，运行时不强制校验，但能配合 IDE、
#           mypy、pyright 做静态检查。Python 3.10+ 可用 | 直接表示联合类型。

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
