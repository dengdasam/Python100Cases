# 实例116：functools.lru_cache
#
# 题目：用 lru_cache 缓存函数结果，把指数级的递归降为线性，并观察缓存命中情况。
#
# 程序分析：lru_cache 以参数为键缓存返回值（要求参数可哈希）。
#           适合「纯函数 + 重复调用」的场景，如递归、配置读取。
#           注意：缓存会占内存，maxsize 不是 None 时按 LRU 淘汰。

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
