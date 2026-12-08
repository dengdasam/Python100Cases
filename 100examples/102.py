# 实例102：海象运算符
#
# 题目：用海象运算符 := 在表达式中完成赋值，简化 while 循环与列表推导式。
#
# 程序分析：:= 的正式名称是「赋值表达式」，它把赋值变成有返回值的表达式。
#           常见用途：① while 循环里避免重复调用；② 推导式里复用计算结果。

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
