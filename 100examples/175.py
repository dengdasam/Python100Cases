# 题目：定时任务与周期性执行
# 五种方案，适用场景完全不同：
#   1. time.sleep 循环      最简单，精度差，会累积误差
#   2. sched 模块           单线程调度器，支持优先级
#   3. threading.Timer      一次性延迟执行
#   4. 时间对齐 sleep       每整点/每 5 分钟跑一次，必须补偿误差
#   5. cron / Windows 计划任务  生产环境首选，进程崩了也有守护
#
# 关键认知：sleep(60) 不等于「每 60 秒一次」，因为任务本身耗时没算进去。

import sched
import threading
import time
from datetime import datetime, timedelta


def demo_naive():
    """朴素实现：误差会累积。"""
    trace = []
    t0 = time.perf_counter()
    for i in range(3):
        trace.append(time.perf_counter() - t0)
        time.sleep(0.05)
        # 模拟任务耗时 20ms
        time.sleep(0.02)
    return [round(x, 4) for x in trace]


def demo_compensated():
    """补偿实现：用绝对时间基准，扣掉任务耗时。"""
    trace = []
    t0 = time.perf_counter()
    interval = 0.05
    for i in range(3):
        trace.append(time.perf_counter() - t0)
        next_at = t0 + (i + 1) * interval
        time.sleep(0.015)                    # 模拟任务耗时
        remain = next_at - time.perf_counter()
        if remain > 0:
            time.sleep(remain)               # 只补不足的部分
        else:
            trace.append(f'第{i}轮已超时 {-remain:.4f}s')
    return [round(x, 4) if isinstance(x, float) else x for x in trace]


def next_run_times(spec_hour, spec_minute, count=3, now=None):
    """计算接下来 count 次该在什么时刻执行（用于 cron 类逻辑）。"""
    now = now or datetime.now()
    out = []
    t = now
    for _ in range(count):
        candidate = t.replace(hour=spec_hour, minute=spec_minute,
                              second=0, microsecond=0)
        if candidate <= t:
            candidate += timedelta(days=1)
        out.append(candidate)
        t = candidate
    return out


def sleep_until(target):
    """睡到指定的绝对时刻，这是「整点执行」的正确写法。"""
    delta = (target - datetime.now()).total_seconds()
    if delta > 0:
        time.sleep(delta)
    return datetime.now()


def demo_sched():
    """sched 模块：单线程调度，支持优先级。"""
    s = sched.scheduler(time.time, time.sleep)
    log = []
    start = time.time()

    def job(name, prio):
        log.append((name, prio, round(time.time() - start, 3)))

    s.enter(0.15, 2, job, ('低优先级', 2))
    s.enter(0.05, 1, job, ('高优先级', 1))
    s.enter(0.10, 1, job, ('同时刻先执行', 1))
    s.run()
    return log


def demo_timer():
    """threading.Timer：后台线程延迟执行，不阻塞主流程。"""
    done = threading.Event()
    result = {}

    def work():
        result['at'] = round(time.time() - t0, 3)
        done.set()

    t0 = time.time()
    t = threading.Timer(0.08, work)
    t.start()
    done.wait(timeout=2)
    t.cancel()                              # 已执行完，cancel 无副作用
    return result.get('at')


def retry_with_backoff(func, attempts=4, base=0.01):
    """退避重试：失败后等 0.01, 0.02, 0.04 秒再试。
    这是处理不稳定网络最实用的模式。"""
    waits = []
    for i in range(attempts):
        try:
            return func(i), waits
        except Exception:
            if i == attempts - 1:
                raise
            wait = base * (2 ** i)
            waits.append(round(wait, 4))
            time.sleep(wait)
    return None, waits


def rate_limit_demo(calls, window=0.05):
    """令牌桶的简化版：限制窗口内的调用次数。"""
    allowed = 0
    t0 = time.perf_counter()
    next_slot = t0
    for _ in range(calls):
        now = time.perf_counter()
        if now >= next_slot:
            allowed += 1
            next_slot = max(now, next_slot) + window
        else:
            time.sleep(next_slot - now)
            allowed += 1
            next_slot += window
    return allowed, round(time.perf_counter() - t0, 3)


if __name__ == '__main__':
    print('=== 1. 朴素 sleep 的误差累积 ===')
    print('  每轮间隔 0.05s，任务耗时 0.02s')
    print('  实际触发时刻:', demo_naive())
    print('  理论应为 [0.0, 0.05, 0.10]，实际越跑越偏')
    print()

    print('=== 2. 补偿后的效果 ===')
    print('  实际触发时刻:', demo_compensated())
    print('  用绝对基准扣掉任务耗时，误差不再累积')
    print()

    print('=== 3. 每天固定时刻执行 ===')
    now = datetime(2026, 12, 7, 15, 30, 0)
    print('  假设现在:', now)
    print('  每天 09:00 执行，接下来 3 次:')
    for t in next_run_times(9, 0, 3, now):
        print('   ', t)
    print('  每天 15:00 执行（今天已过），接下来 3 次:')
    for t in next_run_times(15, 0, 3, now):
        print('   ', t)
    print()

    print('=== 4. sched 模块（带优先级）===')
    for name, prio, at in demo_sched():
        print(f'  {at:.3f}s  {name} (优先级 {prio})')
    print('  同一时刻，优先级数字小的先执行')
    print()

    print('=== 5. threading.Timer（后台延迟）===')
    at = demo_timer()
    print(f'  设定 0.08s 后执行，实际 {at}s')
    print('  优点：不阻塞主线程；缺点：只能一次性，重复执行要自己重新 start')
    print()

    print('=== 6. 指数退避重试 ===')
    attempts = {'n': 0}

    def flaky(i):
        attempts['n'] += 1
        if i < 2:
            raise ConnectionError('模拟网络抖动')
        return f'第 {i + 1} 次成功'

    result, waits = retry_with_backoff(flaky)
    print('  结果:', result)
    print('  各次等待:', waits, '（每次翻倍）')
    print('  这是处理 HTTP 502、数据库连接池耗尽的标准做法')
    print()

    print('=== 7. 限速（令牌桶简化版）===')
    n, cost = rate_limit_demo(5, window=0.02)
    print(f'  5 次调用，每次至少间隔 0.02s，实际耗时 {cost}s')
    print('  用于控制对外部 API 的请求频率')
    print()

    print('=== 8. 生产环境怎么做 ===')
    for scene, solution in [
        ('Linux 服务器    ', 'cron / systemd timer'),
        ('Windows 服务器  ', 'schtasks / 任务计划程序'),
        ('容器环境        ', 'Kubernetes CronJob'),
        ('Python 纯进程内  ', 'APScheduler（支持 cron 表达式、持久化）'),
        ('异步项目        ', 'asyncio 的 loop.call_later / aiohttp 配合'),
    ]:
        print(f'  {scene} -> {solution}')
    print()

    print('=== 9. 自己写调度器的必备检查 ===')
    for item in [
        '任务异常必须捕获，否则整个循环线程会挂掉',
        '长任务要加超时，避免下一轮叠上来',
        '计算下次执行时间要用绝对时间，不要累加 sleep',
        '进程退出要能优雅停止（用 Event 而不是死循环 True）',
        '同一定时任务在多实例部署时要加锁，否则会重复执行',
    ]:
        print('  - ' + item)
