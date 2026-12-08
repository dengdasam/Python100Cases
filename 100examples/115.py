# 实例115：带参数的装饰器
#
# 题目：写一个可以接收参数的装饰器，例如 @retry(times=3, delay=0)。
#
# 程序分析：带参数的装饰器需要「三层嵌套」：
#           最外层接收装饰器参数并返回真正的装饰器；
#           中间层接收函数并返回包装函数；
#           最内层执行实际逻辑。
#           所以 @retry(times=3) 是先调用 retry(times=3) 得到装饰器，再装饰函数。

import functools
import time

# 1) 三层结构的带参装饰器
def repeat(times=2, sep=' '):
    """把函数结果重复拼接 times 次。"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            results = [str(func(*args, **kwargs)) for _ in range(times)]
            return sep.join(results)
        return wrapper
    return decorator


@repeat(times=3, sep='|')
def hello():
    return 'Hi'


print(hello())

# 2) 实战：失败自动重试
call_count = {'n': 0}


def retry(times=3, delay=0.0, exceptions=(Exception,)):
    """失败后自动重试，最多 times 次。"""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_error = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_error = e
                    print(f'  第 {attempt} 次失败: {e}')
                    if delay:
                        time.sleep(delay)
            raise last_error
        return wrapper
    return decorator


@retry(times=3)
def unstable():
    """模拟一个前两次失败、第三次成功的接口。"""
    call_count['n'] += 1
    if call_count['n'] < 3:
        raise ConnectionError('网络抖动')
    return '成功'


print('最终结果:', unstable())
print('实际调用次数:', call_count['n'])

# 3) 重试次数耗尽后会抛出最后的异常
@retry(times=2)
def always_fail():
    raise ValueError('永远失败')


try:
    always_fail()
except ValueError as e:
    print('重试耗尽后抛出:', e)

# 4) 装饰器能否不加括号直接用？用「可选参数」技巧可以兼顾
def flexible(func=None, *, times=2):
    """既支持 @flexible 也支持 @flexible(times=3)。"""
    def decorator(f):
        @functools.wraps(f)
        def wrapper(*a, **kw):
            return ' / '.join(str(f(*a, **kw)) for _ in range(times))
        return wrapper

    if func is None:
        return decorator        # 带参数调用：@flexible(times=3)
    return decorator(func)      # 不带参数：@flexible


@flexible
def v1():
    return 'A'


@flexible(times=3)
def v2():
    return 'B'


print('无参装饰:', v1())
print('带参装饰:', v2())
