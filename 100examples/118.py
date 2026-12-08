# 实例118：上下文管理器 with
#
# 题目：自定义一个类，让它支持 with 语句，保证资源用完一定被释放（即使发生异常）。
#
# 程序分析：with 语句会调用 __enter__ 获取资源，退出时调用 __exit__ 释放。
#           __exit__ 收到三个参数（异常类型、值、回溯），返回 True 表示「吞掉异常」，
#           返回 False 或 None 则异常继续向外传播。

# 1) 基础：用一个模拟的连接对象
class FakeConnection:
    def __init__(self, name):
        self.name = name
        self.closed = False

    def __enter__(self):
        print(f'[打开] {self.name}')
        return self                  # __enter__ 的返回值绑定到 as 后面的变量

    def __exit__(self, exc_type, exc_value, traceback):
        self.closed = True
        print(f'[关闭] {self.name}')
        if exc_type:
            print(f'  退出时捕获到异常: {exc_value}')
        return False                 # 返回 False：异常继续向外抛

    def query(self, sql):
        if self.closed:
            raise RuntimeError('连接已关闭')
        return f'执行 {sql} 的结果'


with FakeConnection('连接A') as conn:
    print(conn.query('SELECT 1'))
print('with 结束后状态:', conn.closed)

# 2) 异常时也会释放资源
try:
    with FakeConnection('连接B'):
        raise ValueError('业务出错了')
except ValueError as e:
    print('外层捕获:', e)

# 3) 对比不用 with 的写法：容易漏掉关闭
conn_c = FakeConnection('连接C')
conn_c.query('SELECT 2')
# 如果中间出错，连接就不会关闭 —— 这正是 with 要解决的问题
conn_c.__exit__(None, None, None)

# 4) 返回 True 会吞掉异常（谨慎使用）
class Suppress:
    def __enter__(self):
        print('[进入]')

    def __exit__(self, exc_type, exc_value, traceback):
        print('[退出] 异常被吞掉')
        return True                  # 吞掉异常


with Suppress():
    raise RuntimeError('这个异常不会传播出来')
print('程序继续往下走')

# 5) 同时管理多个资源
with FakeConnection('连接D') as c1, FakeConnection('连接E') as c2:
    print(c1.query('SELECT 3'), '|', c2.query('SELECT 4'))

# 6) __enter__ 不返回 self 的常见情形（返回文件对象等），as 拿到的是返回值
class Collector:
    def __enter__(self):
        self.items = []
        return self.items            # 返回列表而不是自身

    def __exit__(self, *args):
        print('共收集:', len(self.items))


with Collector() as items:
    items.append(1)
    items.append(2)
