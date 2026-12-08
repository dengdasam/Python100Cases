# 实例119：contextlib 简化写法
#
# 题目：用 contextlib 把函数变成上下文管理器，并掌握 suppress、redirect_stdout 等现成工具。
#
# 程序分析：写一个完整类（__enter__/__exit__）略繁琐，
#           @contextmanager 只要一个带 yield 的函数即可：
#           yield 之前相当于 __enter__，之后相当于 __exit__。

import contextlib
import io
import time

# 1) @contextmanager：最常用的简化写法
@contextlib.contextmanager
def timer(name):
    start = time.perf_counter()
    try:
        yield                        # 此处暂停，把控制权交给 with 块
    finally:
        cost = time.perf_counter() - start
        print(f'{name} 耗时 {cost * 1000:.2f} ms')


with timer('计算任务'):
    total = sum(i * i for i in range(100000))
print('结果:', total)

# 2) yield 一个值，供 as 使用
@contextlib.contextmanager
def open_record(title):
    record = {'title': title, 'items': []}
    print(f'[打开] {title}')
    try:
        yield record
    finally:
        print(f'[关闭] {title}，共 {len(record["items"])} 条')


with open_record('销售记录') as rec:
    rec['items'].append('订单1')
    rec['items'].append('订单2')

# 3) 异常处理：with 块内出错也能收到
@contextlib.contextmanager
def safe_zone():
    try:
        yield
    except ValueError as e:
        print('已处理异常:', e)
        # 这里不重新 raise，相当于吞掉异常


with safe_zone():
    raise ValueError('数值不合法')
print('safe_zone 之后继续执行')

# 4) contextlib.suppress：忽略指定异常，比 try-except-pass 更清晰
with contextlib.suppress(FileNotFoundError):
    open('不存在的文件.txt')
print('suppress 忽略了文件不存在的错误')

# 5) contextlib.redirect_stdout：临时改变 print 的输出目标
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    print('这句话被重定向了')
print('捕获到的内容:', buf.getvalue().strip())

# 6) contextlib.closing：给只有 close() 没有 with 的对象补上 with 支持
class LegacyResource:
    def __init__(self):
        self.opened = True

    def close(self):
        self.opened = False
        print('资源已关闭')


res = LegacyResource()
with contextlib.closing(res):
    print('使用中, opened =', res.opened)
print('退出后, opened =', res.opened)

# 7) ExitStack：动态管理数量不定的资源（如批量打开文件）
with contextlib.ExitStack() as stack:
    resources = [stack.enter_context(contextlib.closing(LegacyResource()))
                 for _ in range(3)]
    print('同时打开了', len(resources), '个资源')
print('全部已释放')
