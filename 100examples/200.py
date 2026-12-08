# -*- coding: utf-8 -*-
"""200. threading 与 asyncio 概览

知识点：
  1. GIL：CPython 里多线程不能真正并行计算，但能并行等待 I/O
  2. threading.Thread 启动/join，Lock 保护共享状态
  3. 竞态条件（race condition）演示与加锁修复
  4. ThreadPoolExecutor / concurrent.futures 统一接口
  5. asyncio：协程、await、gather、TaskGroup
  6. 什么时候用线程、什么时候用协程、什么时候该用多进程

注意：本示例以 CPU 密集 vs I/O 密集的对比为主线，运行时间控制在十余秒内。
"""

import threading
import time
import asyncio
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import queue


# -------------------------------------------------------------- GIL 现象
def demo_gil():
    print('  GIL（全局解释器锁）：同一时刻只允许一个线程执行 Python 字节码')
    print('  → CPU 密集任务用多线程不会加速，I/O 密集任务才会')

    def cpu_task(n):
        s = 0
        for i in range(n):
            s += i * i
        return s

    n = 3_000_000
    # 单线程
    t0 = time.perf_counter()
    [cpu_task(n) for _ in range(2)]
    t1 = time.perf_counter()
    print(f'    单线程跑 2 次 CPU 任务   {(t1 - t0) * 1000:>8.1f} ms')

    # 双线程
    t2 = time.perf_counter()
    threads = [threading.Thread(target=cpu_task, args=(n,)) for _ in range(2)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    t3 = time.perf_counter()
    print(f'    双线程跑 2 次 CPU 任务   {(t3 - t2) * 1000:>8.1f} ms')
    ratio = (t3 - t2) / max(t1 - t0, 1e-9)
    if ratio > 0.9:
        print(f'    → 加速比 {ratio:.2f}，没有变快（甚至更慢，线程切换有开销）')
    else:
        print(f'    → 加速比 {ratio:.2f}')

    # I/O 密集
    def io_task():
        time.sleep(0.2)      # 模拟网络请求
        return 'done'

    t4 = time.perf_counter()
    [io_task() for _ in range(5)]
    t5 = time.perf_counter()
    print(f'    单线程跑 5 次 I/O 任务   {(t5 - t4) * 1000:>8.1f} ms')

    t6 = time.perf_counter()
    threads = [threading.Thread(target=io_task) for _ in range(5)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    t7 = time.perf_counter()
    print(f'    5 线程跑 5 次 I/O 任务   {(t7 - t6) * 1000:>8.1f} ms')
    print(f'    → 接近 5 倍加速，因为 sleep 时释放了 GIL')


# ------------------------------------------------------------ 基础线程
def demo_thread_basic():
    results = []

    def worker(name, delay):
        time.sleep(delay)
        results.append((name, round(time.perf_counter() % 100, 3)))

    print('  启动 3 个线程（不 join）→')
    # 注意守卫：Windows 上某些场景需要 if __name__ == '__main__'
    threads = [threading.Thread(target=worker, args=(f'T{i}', 0.05 * (3 - i)),
                                name=f'worker-{i}') for i in range(3)]
    t0 = time.perf_counter()
    for th in threads:
        th.start()
    print('    主线程继续往下跑，此时子线程可能还没结束')
    print('    活跃线程数', threading.active_count())

    for th in threads:
        th.join()            # 等所有线程结束
    elapsed = time.perf_counter() - t0
    print(f'  join 完毕，耗时 {elapsed * 1000:.1f} ms')
    print('  完成顺序', [r[0] for r in results], '← 后启动的先完成')

    # daemon 线程：主线程退出时不等待
    def daemon_job():
        time.sleep(10)

    d = threading.Thread(target=daemon_job, daemon=True)
    d.start()
    print('  daemon 线程已启动，daemon=', d.daemon,
          '（主程序退出时会被强制终止）')
    print('  当前活跃线程数', threading.active_count())

    # 线程信息
    me = threading.current_thread()
    print('  当前线程', me.name, ' is_daemon=', me.daemon,
          ' ident=', me.ident)


# --------------------------------------------------------- 竞态与加锁
def demo_race_condition():
    """不加锁的计数器会丢更新。

    注意：在 CPython 上，如果临界区代码极短（如 counter['v'] += 1），
    线程往往来不及在“读”和“写”之间被切换，竞态可能一次都不出现。
    为了让现象稳定复现，这里主动把 GIL 切换间隔调到极小，并在读取与
    写回之间插入一次 time.sleep(0)——它会强制让出 CPU，模拟真实业务
    中“读出来 → 做点耗时计算 → 写回去”的常见形态。
    """
    import sys
    old_interval = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)      # 极小切换间隔，放大了竞态窗口

    counter = {'value': 0}
    N = 40_000

    def increment_unsafe(n):
        for _ in range(n):
            v = counter['value']    # 读
            time.sleep(0)           # 模拟耗时计算，强制让出 GIL
            v += 1
            counter['value'] = v    # 写

    threads = [threading.Thread(target=increment_unsafe, args=(N // 4,))
               for _ in range(4)]
    t0 = time.perf_counter()
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    t1 = time.perf_counter()
    print(f'  4 线程各加 {N // 4} 次，期望 {N}')
    print(f'    无锁结果 {counter["value"]}  用时 {(t1 - t0) * 1000:.1f} ms')
    lost = N - counter['value']
    print(f'    丢失更新 {lost} 次' + ('  ← 这就是竞态条件' if lost else ''))

    # 加锁版本：重复同样的“读-计算-写”序列，只是整段放进临界区
    counter2 = {'value': 0}
    lock = threading.Lock()

    def increment_safe(n):
        for _ in range(n):
            with lock:
                v = counter2['value']
                time.sleep(0)       # 与无锁版保持相同的操作形态
                v += 1
                counter2['value'] = v

    threads = [threading.Thread(target=increment_safe, args=(N // 4,))
               for _ in range(4)]
    t0 = time.perf_counter()
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    t1 = time.perf_counter()
    print(f'  加锁版本，结果 {counter2["value"]}（应为 {N}）'
          f'  用时 {(t1 - t0) * 1000:.1f} ms')
    print('    → 数值精确正确 ✓')
    print('    → 注意这里反而更慢：锁把并行变成了串行，')
    print('      每次都要抢锁、等锁，而正确性正是用这点性能换来的')

    # 对照实验：如果临界区里没有强制让出，无锁版也可能“看起来正确”
    print('  再做一个对照：临界区极短时，无锁版可能一次都不出错')
    sys.setswitchinterval(old_interval)     # 恢复正常切换间隔
    counter3 = {'value': 0}

    def tiny_inc(n):
        for _ in range(n):
            counter3['value'] += 1

    threads = [threading.Thread(target=tiny_inc, args=(N // 4,))
               for _ in range(4)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    print(f'    极短临界区无锁结果 {counter3["value"]} / {N}'
          + ('  ← 侥幸没出错，但这是运气不是正确'
             if counter3['value'] == N else '  ← 仍然出错'))
    print('    → 这说明：不能靠“跑一万次没出事”来判断线程安全')

    sys.setswitchinterval(old_interval)   # 恢复默认

    # Lock 的几种用法
    print('  锁的三种用法：')
    lk = threading.Lock()
    with lk:
        print('    with lock: 最推荐，异常时也能自动释放')
    lk.acquire()
    try:
        print('    acquire / try-finally: 老写法，等价')
    finally:
        lk.release()
    got = lk.acquire(blocking=False)
    print(f'    acquire(blocking=False) → {got}，非阻塞抢锁')
    if got:
        lk.release()

    # RLock：同一线程可重入
    rlock = threading.RLock()
    with rlock:
        with rlock:
            print('    RLock 嵌套获取成功（同线程可重入）')
    print('    Lock 在同一线程重复 acquire 会死锁！')


def demo_producer_consumer():
    """用 queue 做生产者-消费者，这是线程间最安全的通信方式。"""
    q = queue.Queue(maxsize=3)
    produced = []
    consumed = []
    stop = object()

    def producer():
        for i in range(6):
            q.put(i)              # 队列满时自动阻塞
            produced.append(i)

    def consumer(name):
        while True:
            item = q.get()
            if item is stop:
                q.put(stop)       # 把哨兵传下去，让其他消费者也退出
                break
            consumed.append((name, item))
            time.sleep(0.005)
            q.task_done()

    pw = threading.Thread(target=producer)
    c1 = threading.Thread(target=consumer, args=('C1',))
    c2 = threading.Thread(target=consumer, args=('C2',))
    pw.start()
    c1.start()
    c2.start()
    pw.join()
    q.put(stop)
    c1.join()
    c2.join()

    print('  生产', produced)
    print('  消费（顺序可能与生产不同）', [c[1] for c in consumed])
    print('  两个消费者分工：C1', sum(1 for c in consumed if c[0] == 'C1'),
          '条，C2', sum(1 for c in consumed if c[0] == 'C2'), '条')
    print('  queue 内部已加锁，put/get 都是线程安全的，比手动共享列表可靠')


# --------------------------------------------------------- 线程池
def demo_executor():
    def io_job(i):
        time.sleep(0.05)
        return i * i

    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=4) as ex:
        results = list(ex.map(io_job, range(8)))
    t1 = time.perf_counter()
    print(f'  ThreadPoolExecutor(4) 跑 8 个 50ms 任务')
    print(f'    结果 {results}')
    print(f'    用时 {(t1 - t0) * 1000:.1f} ms（理想约 100ms = 8/4 × 50）')

    # submit 获得 Future，可单独取结果或捕获异常
    def maybe_fail(x):
        if x == 2:
            raise ValueError(f'故意失败 {x}')
        return x

    with ThreadPoolExecutor(max_workers=3) as ex:
        futures = [ex.submit(maybe_fail, i) for i in range(4)]
        print('  submit + Future 的异常处理：')
        for f in futures:
            try:
                print('    结果', f.result())
            except ValueError as e:
                print('    捕获异常：', e)

    # as_completed：谁先完成先处理
    from concurrent.futures import as_completed

    def vary(i):
        time.sleep(0.1 - i * 0.02)
        return i

    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(vary, i) for i in range(4)]
        order = [f.result() for f in as_completed(futs)]
    print('  as_completed 的完成顺序', order, '← 睡得越少越早完成')
    print('  → 与 map 的区别：map 按输入顺序返回，as_completed 按完成顺序')

    # ProcessPoolExecutor：绕过 GIL 做真并行（注意开销大）
    print('  ProcessPoolExecutor 可以真并行（每个进程独立 GIL）：')
    print('    适合 CPU 密集、数据量较大、函数可 pickle 的场景')
    print('    不适合：创建开销大、频繁小任务、大量数据来回传递')


# ------------------------------------------------------------- asyncio
def demo_asyncio():
    async def io_task(name, delay):
        await asyncio.sleep(delay)
        return f'{name}({delay}s)'

    async def main_coro():
        # 串行
        t0 = time.perf_counter()
        a = await io_task('A', 0.1)
        b = await io_task('B', 0.1)
        c = await io_task('C', 0.1)
        t1 = time.perf_counter()
        print(f'    串行 await：{a} {b} {c}  用时 {(t1 - t0) * 1000:.1f} ms')

        # 并发 gather
        t2 = time.perf_counter()
        rs = await asyncio.gather(io_task('A', 0.1),
                                  io_task('B', 0.1),
                                  io_task('C', 0.1))
        t3 = time.perf_counter()
        print(f'    gather 并发：{rs}  用时 {(t3 - t2) * 1000:.1f} ms')

        # TaskGroup（3.11+）：结构化并发，一个失败全部取消
        t4 = time.perf_counter()
        results = []
        async with asyncio.TaskGroup() as tg:
            for name, d in [('A', 0.1), ('B', 0.1), ('C', 0.1)]:
                tg.create_task(io_task(name, d))
        t5 = time.perf_counter()
        print(f'    TaskGroup  用时 {(t5 - t4) * 1000:.1f} ms')

    print('  asyncio 单线程事件循环：')
    asyncio.run(main_coro())

    # 对比：asyncio 与线程做同一件事
    async def many_sleep():
        await asyncio.gather(*[asyncio.sleep(0.02) for _ in range(50)])

    t0 = time.perf_counter()
    asyncio.run(many_sleep())
    t1 = time.perf_counter()
    print(f'  asyncio 并发 50 个 20ms 任务：{(t1 - t0) * 1000:.1f} ms')

    def blocking_sleep():
        time.sleep(0.02)

    t2 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=50) as ex:
        list(ex.map(lambda _: blocking_sleep(), range(50)))
    t3 = time.perf_counter()
    print(f'  50 线程做同样的事：         {(t3 - t2) * 1000:.1f} ms')
    print('  → 两者都很快，但协程只用一个线程，内存开销小得多；')
    print('    线程数上千时上下文切换成本明显，协程上万也能扛')


def demo_wrong_async():
    """在协程里调用阻塞函数的后果。"""
    async def bad():
        time.sleep(0.05)          # 阻塞整个事件循环！
        return 'bad'

    async def good():
        await asyncio.sleep(0.05)  # 让出控制权
        return 'good'

    async def run():
        t0 = time.perf_counter()
        await asyncio.gather(bad(), bad(), bad())
        t1 = time.perf_counter()
        print(f'    协程里用 time.sleep：{(t1 - t0) * 1000:.1f} ms'
              f'（3 × 50ms 串联了）')

        t2 = time.perf_counter()
        await asyncio.gather(good(), good(), good())
        t3 = time.perf_counter()
        print(f'    协程里用 asyncio.sleep：{(t3 - t2) * 1000:.1f} ms'
              f'（真正并发）')

    print('  常见错误：在 async 函数里调用阻塞 API')
    asyncio.run(run())

    print('  正确做法：')
    print('    · 数据库/HTTP 用异步驱动（asyncpg、aiohttp、httpx.AsyncClient）')
    print('    · 没有异步版本的老库 → asyncio.to_thread(fn, *args)')
    print('    · 极重的 CPU 计算 → loop.run_in_executor(ProcessPoolExecutor())')


def demo_decision():
    """选型决策表。"""
    rows = [
        ('I/O 密集 + 少量并发（< 1000）', 'threading / ThreadPoolExecutor',
         '写法最直观，现有同步库可直接用'),
        ('I/O 密集 + 高并发（> 1000）', 'asyncio',
         '单线程事件循环，内存占用低，切换快'),
        ('CPU 密集', 'multiprocessing / ProcessPoolExecutor',
         '每个进程独立 GIL，才能真正并行'),
        ('混合：CPU + I/O', '多进程 + 每进程内异步',
         '先按 CPU 分片，每片内部做异步 I/O'),
        ('简单的定时/后台任务', 'threading.Timer 或 APScheduler',
         '别自己写 sleep 循环'),
        ('只是想让主线程不被卡住', 'ThreadPoolExecutor(max_workers=1)',
         '最简单的“丢到后台”方案'),
    ]
    print(f'  {"场景":<28} {"推荐方案":<34} 说明')
    print('  ' + '-' * 92)
    for scene, rec, note in rows:
        print(f'  {scene:<28} {rec:<34} {note}')

    print('  补充：')
    print('    · GIL 在 Python 3.13 起有 free-threaded 实验版本（--disable-gil）')
    print('      但生态兼容性仍需观察，生产环境暂不建议')
    print('    · 线程不安全的数据结构：list/dict 的单次操作有 GIL 保护，')
    print('      但“读-改-写”组合不原子，需要锁')
    print('    · 死锁排查：用 faulthandler.dump_traceback_later() 打印所有栈')


def demo_compare_all():
    """同一任务三种方案的实测对比。"""
    def work(_):
        time.sleep(0.02)
        return 1

    n = 40
    print(f'  {n} 个 20ms 的 I/O 任务：')

    t0 = time.perf_counter()
    [work(i) for i in range(n)]
    t1 = time.perf_counter()
    serial = (t1 - t0) * 1000
    print(f'    串行          {serial:>7.1f} ms')

    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=20) as ex:
        list(ex.map(work, range(n)))
    t1 = time.perf_counter()
    threaded = (t1 - t0) * 1000
    print(f'    20 线程池     {threaded:>7.1f} ms   加速 {serial / threaded:.1f}x')

    async def awork(_):
        await asyncio.sleep(0.02)

    async def arun():
        await asyncio.gather(*[awork(i) for i in range(n)])

    t0 = time.perf_counter()
    asyncio.run(arun())
    t1 = time.perf_counter()
    aio = (t1 - t0) * 1000
    print(f'    asyncio 并发  {aio:>7.1f} ms   加速 {serial / aio:.1f}x')

    print('  注意：这是 I/O 场景（sleep 会释放 GIL），所以线程和协程都快；')
    print('        换成纯 CPU 计算，多线程的加速比会退化到 1 左右。')


def main():
    print('=== 1. GIL：多线程对 CPU / I/O 的差异 ===')
    demo_gil()
    print('=== 2. 线程基础操作 ===')
    demo_thread_basic()
    print('=== 3. 竞态条件与 Lock ===')
    demo_race_condition()
    print('=== 4. 生产者-消费者（queue）===')
    demo_producer_consumer()
    print('=== 5. ThreadPoolExecutor ===')
    demo_executor()
    print('=== 6. asyncio 协程 ===')
    demo_asyncio()
    print('=== 7. 协程里调用阻塞函数 ===')
    demo_wrong_async()
    print('=== 8. 选型决策表 ===')
    demo_decision()
    print('=== 9. 三种方案实测对比 ===')
    demo_compare_all()


if __name__ == '__main__':
    main()
