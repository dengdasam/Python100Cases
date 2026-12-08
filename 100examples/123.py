# 实例123：格式化规范 format spec
#
# 题目：深入 format 的格式规范，实现自定义对象的格式化、以及日期/容器的格式化。
#
# 程序分析：format(value, spec) 会优先调用 value.__format__(spec)。
#           给自定义类实现 __format__，就能支持 f'{obj:xxx}' 这种语法。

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
