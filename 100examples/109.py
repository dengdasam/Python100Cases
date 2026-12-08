# 实例109：match 模式匹配
#
# 题目：用 match-case（Python 3.10+）替代冗长的 if-elif 链，并理解它与 switch 的区别。
#
# 程序分析：match 不是简单的值比较，而是「模式匹配」：
#           case 后面写的是模式，可以带守卫条件（if），匹配成功才进入分支。
#           _ 是通配符，等价于 default。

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
