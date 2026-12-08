# 实例111：推导式进阶
#
# 题目：掌握嵌套推导式、条件过滤、字典与集合推导，以及它们的等价 for 循环写法。
#
# 程序分析：推导式 = [表达式 for 变量 in 可迭代对象 if 条件]。
#           多层 for 时「从左到右」对应嵌套循环的外层到内层，容易写反。

# 1) 基础：列表推导 vs 等价 for 循环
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
