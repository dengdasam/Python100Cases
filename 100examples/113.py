# 实例113：生成器流水线
#
# 题目：把多个生成器串成流水线，像 Unix 管道一样逐条处理数据，全程不把数据集整体加载进内存。
#
# 程序分析：每个生成器只负责一件事，用 for 串起来即可。
#           这种写法的内存占用是常数级，可以处理远大于内存的数据。

# 模拟一份日志文件（真实场景是 open(file)）
raw_lines = [
    '2026-01-15 10:01:02 INFO  user=alice action=login',
    '2026-01-15 10:02:11 ERROR user=bob action=pay msg=timeout',
    '',
    '2026-01-15 10:03:45 INFO  user=alice action=logout',
    '2026-01-15 10:04:02 ERROR user=alice action=pay msg=declined',
    '这是一行格式不对的脏数据',
    '2026-01-15 10:05:30 WARN  user=carol action=retry',
]


# ---- 流水线第 1 级：过滤空行 ----
def non_empty(lines):
    for line in lines:
        if line.strip():
            yield line


# ---- 第 2 级：解析成字典，解析失败的丢掉 ----
def parse(lines):
    for line in lines:
        parts = line.split()
        if len(parts) < 4:
            continue                      # 脏数据，跳过
        yield {
            'date': parts[0],
            'time': parts[1],
            'level': parts[2],
            'detail': ' '.join(parts[3:]),
        }


# ---- 第 3 级：只保留指定级别 ----
def filter_level(records, *levels):
    wanted = set(levels)
    for r in records:
        if r['level'] in wanted:
            yield r


# ---- 第 4 级：提取用户名 ----
def extract_user(records):
    for r in records:
        user = 'unknown'
        for part in r['detail'].split():
            if part.startswith('user='):
                user = part.split('=')[1]
        yield user


# ---- 组装流水线 ----
pipeline = extract_user(
    filter_level(
        parse(non_empty(raw_lines)),
        'ERROR',
    )
)

# 逐条消费，全部处理完也只占用一个元素的内存
print('出错的用户名:')
for user in pipeline:
    print(' ', user)


# ---- 对比：不用流水线的写法会把所有中间结果都建出来 ----
def pipeline_pythonic(lines):
    """同样逻辑，用生成器表达式写更紧凑。"""
    parsed = (line.split() for line in lines if line.strip() and len(line.split()) >= 4)
    errors = (p for p in parsed if p[2] == 'ERROR')
    return [next(x.split('=')[1] for x in p[3:] if x.startswith('user=')) for p in errors]


print('等价写法结果:', pipeline_pythonic(raw_lines))


# ---- 实战技巧：用 itertools.tee 复制一个生成器 ----
from itertools import tee

src = (x for x in range(5))
a, b = tee(src)
print('tee 副本1:', list(a))
print('tee 副本2:', list(b))
