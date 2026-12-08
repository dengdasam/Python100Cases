# 实例112：生成器表达式与 yield
#
# 题目：理解生成器「按需产出」的机制，对比它与列表在内存占用上的差别，并演示 send 传值。
#
# 程序分析：函数里出现 yield 就变成生成器函数。每次 next() 执行到 yield 就暂停并返回值，
#           状态（局部变量、执行位置）会保留，下次调用从暂停处继续。
#           生成器只能遍历一次。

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
