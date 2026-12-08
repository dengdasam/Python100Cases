# 题目：logging 日志系统
# print 只能看，logging 才能管：分级、格式化、分流、按大小/时间切割。
# 四个概念要分清：
#   Logger        程序员直接调用的对象
#   Handler       决定日志写到哪里（控制台/文件/网络）
#   Formatter     决定日志长什么样
#   Level         决定哪些日志被放行
#
# 关键陷阱：basicConfig 只在第一次调用时生效，之后想改必须动 handler。

import io
import logging
import logging.handlers
import os
import tempfile


def demo_levels():
    """用一个内存 handler 捕获日志，避免污染控制台输出。"""
    stream = io.StringIO()
    logger = logging.getLogger('demo.levels')
    logger.setLevel(logging.DEBUG)
    logger.propagate = False            # 不向上传播，避免重复输出
    logger.handlers.clear()

    h = logging.StreamHandler(stream)
    h.setLevel(logging.DEBUG)
    h.setFormatter(logging.Formatter('%(levelname)-8s %(message)s'))
    logger.addHandler(h)

    logger.debug('调试信息，只有开发者关心')
    logger.info('正常流程')
    logger.warning('有隐患但不影响运行')
    logger.error('出错了，功能受影响')
    logger.critical('系统不可用')
    return stream.getvalue()


def demo_level_filter():
    """设置 level 之后，低于它的日志会被直接丢弃（且不产生字符串拼接开销）。"""
    stream = io.StringIO()
    logger = logging.getLogger('demo.filter')
    logger.setLevel(logging.WARNING)
    logger.propagate = False
    logger.handlers.clear()
    h = logging.StreamHandler(stream)
    h.setFormatter(logging.Formatter('%(levelname)s %(message)s'))
    logger.addHandler(h)

    logger.debug('不该出现')
    logger.info('不该出现')
    logger.warning('应该出现')
    return stream.getvalue()


def demo_formatter():
    """Formatter 的常用占位符一览。"""
    stream = io.StringIO()
    logger = logging.getLogger('demo.fmt')
    logger.setLevel(logging.DEBUG)
    logger.propagate = False
    logger.handlers.clear()
    h = logging.StreamHandler(stream)
    h.setFormatter(logging.Formatter(
        '[%(asctime)s] %(levelname)-7s %(name)s:%(lineno)d %(funcName)s - %(message)s',
        datefmt='%H:%M:%S'))
    logger.addHandler(h)

    def some_function():
        logger.info('这条日志能显示函数名和行号')

    some_function()
    return stream.getvalue()


def demo_exception():
    """exc_info=True 会把完整堆栈写进日志，比 str(e) 有用得多。"""
    stream = io.StringIO()
    logger = logging.getLogger('demo.exc')
    logger.setLevel(logging.ERROR)
    logger.propagate = False
    logger.handlers.clear()
    h = logging.StreamHandler(stream)
    h.setFormatter(logging.Formatter('%(levelname)s %(message)s'))
    logger.addHandler(h)

    try:
        1 / 0
    except ZeroDivisionError:
        logger.error('计算失败', exc_info=True)
    out = stream.getvalue()
    # 只保留最后两行，避免输出太长
    lines = out.strip().splitlines()
    return '\n'.join(lines[:2] + ['...'] + lines[-1:])


def demo_file_handler(td):
    """文件 + 控制台双输出，是最常见的组合。"""
    path = os.path.join(td, 'app.log')
    logger = logging.getLogger('demo.file')
    logger.setLevel(logging.INFO)
    logger.propagate = False
    logger.handlers.clear()

    fh = logging.FileHandler(path, encoding='utf-8')
    fh.setFormatter(logging.Formatter('%(asctime)s|%(levelname)s|%(message)s',
                                      datefmt='%Y-%m-%d %H:%M:%S'))
    logger.addHandler(fh)

    logger.info('用户登录 user=张三')
    logger.warning('库存不足 sku=10023')
    logger.error('支付失败 order=SO001')
    fh.close()

    with open(path, encoding='utf-8') as f:
        return path, f.read()


def demo_rotating(td):
    """按大小切割：单个文件到 1KB 就换新文件，最多保留 3 个。
    这是长期运行的服务必备，否则日志会撑爆磁盘。"""
    path = os.path.join(td, 'rotate.log')
    logger = logging.getLogger('demo.rotate')
    logger.setLevel(logging.INFO)
    logger.propagate = False
    logger.handlers.clear()

    rh = logging.handlers.RotatingFileHandler(
        path, maxBytes=1024, backupCount=3, encoding='utf-8')
    rh.setFormatter(logging.Formatter('%(message)s'))
    logger.addHandler(rh)

    for i in range(200):
        logger.info(f'第 {i:03d} 条日志，填充内容用于触发切割 ' + 'x' * 20)
    rh.close()

    files = sorted(f for f in os.listdir(td) if f.startswith('rotate.log'))
    sizes = {f: os.path.getsize(os.path.join(td, f)) for f in files}
    return files, sizes


if __name__ == '__main__':
    print('=== 五个日志级别 ===')
    for line in demo_levels().strip().splitlines():
        print('  ' + line)
    print()
    print('  级别从低到高: DEBUG(10) < INFO(20) < WARNING(30) < ERROR(40) < CRITICAL(50)')
    print()

    print('=== level 过滤（设为 WARNING）===')
    for line in demo_level_filter().strip().splitlines():
        print('  ' + line)
    print('  只有 WARNING 及以上被放行')
    print()

    print('=== Formatter 占位符 ===')
    for line in demo_formatter().strip().splitlines():
        print('  ' + line)
    print('  可用字段: asctime levelname name lineno funcName message process threadName')
    print()

    print('=== 异常堆栈 ===')
    for line in demo_exception().splitlines():
        print('  ' + line)
    print()

    with tempfile.TemporaryDirectory() as td:
        print('=== 写文件 ===')
        path, content = demo_file_handler(td)
        print(f'  写入 {path}')
        for line in content.strip().splitlines():
            print('  ' + line)
        print()

        print('=== 按大小切割 ===')
        files, sizes = demo_rotating(td)
        for f in files:
            print(f'  {f:16} {sizes[f]:5} 字节')
        print('  切割规则: 单个文件超 1024 字节就滚动，最多保留 3 个备份')
        print()

    print('=== 最佳实践 ===')
    print('  1. 用 logger = logging.getLogger(__name__)，别用 root logger')
    print('  2. 库代码里不要自己加 handler，交给调用方配置')
    print('  3. 用 %s 占位符而不是 f-string：')
    print('     logger.debug("x=%s", x) 即使日志被过滤也不会拼接字符串')
    print('  4. 长期运行的服务必须配 RotatingFileHandler 或 TimedRotatingFileHandler')
