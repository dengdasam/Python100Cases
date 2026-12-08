# 实例101：f-string 格式化大全
#
# 题目：用 f-string 完成常见的格式化需求：对齐、填充、千分位、百分比、精度控制，
#       以及在 f-string 里直接写表达式和调用函数。
#
# 程序分析：f-string 的格式规范写作 {值:格式}，完整语法是
#           [[填充]对齐][符号][#][0][宽度][,][.精度][类型]
#           对齐符号：> 右对齐、< 左对齐、^ 居中、= 数字符号后对齐。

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
