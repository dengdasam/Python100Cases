#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Python100Cases 断言测试。

对每个示例运行 `--demo`，把实际输出与 tests/expected/*.txt 中的期望值比对。
与 run_all.py 的区别：
    run_all.py  —— 只检查「能不能跑起来」（退出码 / 超时）
    run_tests.py —— 检查「结果对不对」（输出内容逐行比对）

用法:
    python run_tests.py               # 测试全部 200 题
    python run_tests.py 003 069 080   # 只测指定题目
    python run_tests.py --update 003  # 用当前实际输出重写期望值（人工确认后再用）
    python run_tests.py -v            # 显示差异明细
    python run_tests.py --range 101 150  # 只测某个区间

不稳定输出的处理（三层）:
    1. MASK_PATTERNS —— 通用归一化：把耗时、内存地址、时间戳、临时路径、
       随机 UUID 等替换成占位符，再做逐行比对。这是主力手段。
    2. PATTERN_CASES —— 整段输出完全不可预测的题目（如纯随机数），
       按行用正则校验格式。
    3. SKIP_CASES    —— 依赖图形库、无法在无人值守环境比对的题目。
"""
import argparse
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES_DIR = os.path.join(HERE, '100examples')
EXPECTED_DIR = os.path.join(HERE, 'tests', 'expected')

TOTAL_CASES = 200

# 单题超时（秒）。200 的并发实测约 4.6s，慢机器/CI 上会成倍放大，
# 因此默认给到 60s，避免把「慢」误判成「挂」。可用 --timeout 覆盖。
TIMEOUT = 60

# ---------------------------------------------------------------- 归一化
# 每条规则：(正则, 替换文本)。按顺序应用，越具体的规则越靠前。
MASK_PATTERNS = [
    # ---- 第一优先级：随机标识符 ----------------------------------------
    # 这些名字里可能混着纯数字段（tmp86w6qb、raw_83_ikjor），
    # 必须先于 <TIME>/<RATIO>/<FLOAT> 处理，否则会被数字规则抢先切碎。
    # 临时目录完整路径：.../tmpXXXXXXXX/...
    (re.compile(r'(?:[A-Za-z]:)?[\\/][^\s]*?tmp[a-z0-9_]{6,}[^\s]*'), '<TMPPATH>'),
    # 小写标识符 + 随机段：myapp_gpk9646__tmp、report_x_jwi29a
    (re.compile(r'\b[a-z]{2,}_[a-z0-9_]{6,}\b(?=\.[a-z]{2,}|\s|$)'), '<TMPNAME>'),
    # tmp 前缀的随机名：tmp86w6qb、tmpl_1q6oox、tmp0yijksbb
    # 随机段至少 6 位（tmp 后紧跟的那一位另算，故此处用 {5,}）
    (re.compile(r'\btmp[a-z0-9][a-z0-9_]{5,}\b'), '<TMPNAME>'),
    # uuid4 随机 / uuid1 含时间
    (re.compile(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}'),
     '<UUID>'),
    # secrets 类真随机串：十六进制 / urlsafe base64 / sk_ 前缀 Key
    (re.compile(r'(token_hex\(\d+\)\s+)[0-9a-f]{8,}'), r'\1<HEX>'),
    (re.compile(r'(token_urlsafe\(\d+\)\s+)[A-Za-z0-9_-]{8,}'), r'\1<B64>'),
    (re.compile(r'(sk_)[A-Za-z0-9_-]{8,}'), r'\1<KEY>'),
    (re.compile(r'(randbits\(\d+\)\s+)\d+'), r'\1<RAND>'),
    (re.compile(r'(验证码\s+)\d{4,8}'), r'\1<RAND>'),
    (re.compile(r'(randbelow\(\d+\)\s+)\d+'), r'\1<RAND>'),
    (re.compile(r'(choice\("?[A-Za-z]{3,}"?\)\s+)[A-Za-z]{1,3}\s*$'), r'\1<RAND>'),
    # 竞态条件复盘数（每次运行丢多少更新天然不同）：无锁结果 9618 / 丢失更新 30382 次
    (re.compile(r'(无锁结果\s+)\d+'), r'\1<RAND>'),
    (re.compile(r'(丢失更新\s+)\d+'), r'\1<RAND>'),
    # random 系列的随机样本（含浮点、元组、字符串列表）
    (re.compile(r'(Random\(1\) 的第一个数\s+)[\d.]+'), r'\1<RAND>'),
    (re.compile(r'(攻击者用 Random\(1\) 重现\s+)[\d.]+'), r'\1<RAND>'),
    (re.compile(r'(betavariate\(2, 5\)\s+)[\d.]+'), r'\1<RAND>'),
    (re.compile(r'(expovariate\(1/10\)\s+)[\d.]+'), r'\1<RAND>'),
    (re.compile(r'(triangular\(1, 5, 3\)\s+)[\d.]+'), r'\1<RAND>'),

    # ---- 第二优先级：时间与环境数值 -------------------------------------
    # 内存地址：<generator object ... at 0x7f8a...>、<__main__.Foo object at 0x...>
    (re.compile(r'0x[0-9a-fA-F]{6,16}'), '0xADDR'),
    # id() / 线程 ident 等裸十进制地址（9 位以上数字，不会误伤业务数据）
    (re.compile(r'(?<=id\([a-z]\) = )\d{9,}'), '<ADDR>'),
    (re.compile(r'(?<=ident=)\d+'), '<ADDR>'),
    (re.compile(r'(?<=ident= )\d+'), '<ADDR>'),
    # upgrade 版本号里的整数时间戳（mtime= / atime= / 时间戳 = 1796639439）
    (re.compile(r'(?<=mtime=)\d{9,}'), '<EPOCH>'),
    (re.compile(r'(?<=mtime= )\d{9,}'), '<EPOCH>'),
    (re.compile(r'(?<=atime=)\d{9,}'), '<EPOCH>'),
    (re.compile(r'(?<=atime= )\d{9,}'), '<EPOCH>'),
    (re.compile(r'(?<=时间戳 = )\d{9,}'), '<EPOCH>'),
    # 耗时：28.63 ms / 0.042 ms / 1200.5 毫秒 / 1.58ms / 3.2us / 0.0038s
    # 毫秒/微秒级一定有前缀字母；裸的秒要排除「紧跟在字母数字后」的写法
    # （如 1h30m15s 里的 15s 是时长字面量，不是耗时统计）。
    (re.compile(r'\d+(?:\.\d+)?\s*(?:ms|毫秒|微秒|us|µs)(?![\w])'), '<TIME>'),
    (re.compile(r'(?<![\w.])\d+(?:\.\d+)?s(?![\w])'), '<TIME>s'),
    # 加速倍数：快约 106.1 倍 / 679 倍 / 加速 18.2x
    (re.compile(r'\d+(?:\.\d+)?\s*倍(?![\w])'), '<RATIO>'),
    (re.compile(r'\d+(?:\.\d+)?x(?![\w])'), '<RATIO>'),
    # 时间戳：2026-12-07 18:25:19 / ISO 8601 带 T 与时区 / [18:25:19]
    (re.compile(r'\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2}(?:\.\d+)?'
                r'(?:Z|[+-]\d{2}:\d{2})?'), '<DATETIME>'),
    (re.compile(r'\[\d{2}:\d{2}:\d{2}\]'), '[<HMS>]'),
    # 分钟级时间（待办 created 字段）：2026-12-07 18:25
    (re.compile(r'\d{4}-\d{2}-\d{2} \d{2}:\d{2}(?!:)'), '<DATETIME>'),
    # 星期几（跟着日期一起变）：2026-12-08 周二 →  星期几     2 （1=周一） 周二
    (re.compile(r'((?:星期几|weekday)\s+)\d\s*(（1=周一）)?\s*周[一二三四五六日]'),
     r'\1<DOW>\2 <DOW>'),
    (re.compile(r'((?:星期几|weekday)\s+)\d\b'), r'\1<DOW>'),
    # 注：随机列表的掩码不放这里 —— 数组内容多半是教学核心（如 128/130 的
    # 排序过程），一刀切会把断言废掉。改由 RANDLIST_CASES 按题启用。
    # 磁盘可用空间会随时间漂移：62.49 GB / 651.64 GB / 可用 1.2 TB
    (re.compile(r'\d+(?:\.\d+)?\s*(?:GB|MB|TB)(?![\w])'), '<DISK>'),
    # 平台名称直出（161）：win32 / linux / darwin
    (re.compile(r'(平台\s*:\s*)(win32|linux|darwin|cygwin|freebsd\d*)'), r'\1<PLATFORM>'),
    # 平台限定的补充说明（194）：Windows 才有「（返回码 0 表示成功）」
    (re.compile(r'\s*（返回码 0 表示成功）'), ''),
    # 文件权限位（196）：Windows 报 666，POSIX 报 0o600
    (re.compile(r'(实测 mkstemp 创建的文件权限位为\s*)(?:666|0o\d+)'), r'\1<MODE>'),
    # 平台限定的权限说明段（196）：Win 有两行说明，POSIX 只有一行，
    # 统一折叠为一条占位说明，且随后的续行全部丢弃，避免行数差异。
    (re.compile(r'^\s*→ Windows 上 st_mode 是模拟出来的.*$'), '    → <MODE-NOTE>'),
    (re.compile(r'^\s*实际保护靠 %TEMP% 目录本身的用户权限.*$'), '<DROP>'),
    (re.compile(r'^\s*→ POSIX 上是 0o600.*$'), '    → <MODE-NOTE>'),
    (re.compile(r'^\s*实际保护靠 %TEMP%.*$'), '<DROP>'),
    # 归档/临时文件字节数（随压缩实现与文件名变化）：343 字节 / 大小 444 字节
    (re.compile(r'(\d+) 字节'), r'<BYTES> 字节'),
    # 浮点计时（秒）：核心 python 输出形如 0.0709
    (re.compile(r'(?<![\w.])\d\.\d{3,}(?![\w.])'), '<FLOAT>'),
]

# 只对「数组内容本身随机生成」的题启用列表掩码。
# 这类题的输出整体不可复现，逐元素比对没有意义；但行结构、标签仍需比对。
# 务必逐题确认过源脚本里是 random 采样 —— 128/130/132/138/139/140 用的是
# 固定演示数组（排序过程就是教学核心），绝不能放进来。
RANDLIST_CASES = {'175', '184', '189'}
RANDLIST_PATTERNS = [
    # 至少 4 个元素的纯数字列表 → 视为抽样/随机数据
    (re.compile(r'\[\d+(?:\.\d+)?(?:, \d+(?:\.\d+)?){3,}\]'), '<RANDLIST>'),
    # 含浮点或 3 位以上整数的列表 → 同样是随机数据
    (re.compile(r'\[[^\]]*?(?:\d+\.\d+|\b\d{3,}\b)[^\]]*?(?:, [^\]]*){1,}\]'),
     '<RANDLIST>'),
]

# 集合/字典字面量的迭代顺序在不同进程间不稳定（哈希随机化），
# 这里把 {...} / frozenset({...}) 里的元素按字面排序后再比较。
_SET_LITERAL = re.compile(r'(frozenset\(\{|\{)([^{}\[\]]*?)(\})')

# 输出不确定的示例：不比对完整输出，只用正则校验每一行的格式
# 值为「每行应匹配的正则」列表；用 'repeat' 表示该正则重复匹配任意多行
TIME_FMT = r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$'
PATTERN_CASES = {
    # --- 原 100 题 ---
    # 暂停/时间类：循环 4 次，每次一行
    '009': [r'^\d+$'] * 4,
    '010': [TIME_FMT] * 4,
    # 日期类：今天 / 指定日期(2333-02-03) / dd/mm/yyyy / 指定日期(1111-02-03 换算成 1133)
    '016': [r'^\d{4}-\d{2}-\d{2}$'] * 2 + [r'^\d{2}/\d{2}/\d{4}$']
           + [r'^\d{4}-\d{2}-\d{2}$'],
    # 三个时间字符串：本地时间 / 本地时间 / UTC 时间
    '091': [r'^\w{3} \w{3} +\d+ \d{2}:\d{2}:\d{2} \d{4}$'] * 3,
    # 092: 打印 0..2999 共 3000 行，最后一行输出耗时（浮点秒）
    '092': [r'^\d+$'] * 3000 + [r'^\d+\.\d+$'],
    # 093: 打印 0..99 共 100 行，最后一行输出耗时
    '093': [r'^\d+$'] * 100 + [r'^different is +\d+\.\d+$'],
    # 随机浮点
    '050': [r'^\d+\.\d+$'],
    # 交互式猜数字，demo 输入有限，只校验首行提示
    '094': [r'^do you want to play'],
}

# 「模式替换」类：整行不可预测时，不放过整行，而是把该行的结论部分
# 挖成占位符，再与基线比对。用于「结论随机器性能漂移」的题
# （如 198 的 memoryview 更快/没更快、200 的加速比有/无提升）——
# 既保留了大部分正文的严格比对，又不会被分支结论卡住。
# 替换文本不带缩进：缩进统一由 mask_lines 收尾处理，避免基准/实际不一致。
NOTE_MASKS = {
    '198': [
        # memoryview 可能更快也可能不更快，整段结论按占位符处理
        (re.compile(r'^\s*→ (?:memoryview 确实更快|本次 memoryview 没有更快).*$'),
         '→ <MV-CONCLUSION>'),
        (re.compile(r'^\s*而 memoryview 的创建本身有开销.*$'), ''),
    ],
    '200': [
        # CPU 双线程加速比会在 0.8~1.1 之间徘徊，结论是「没有提升」
        (re.compile(r'^\s*→ 加速比 \d+\.\d+.*$'), '→ <GIL-CONCLUSION>'),
    ],
    # 190 的通用日期掩码由 DATE_MASK_CASES 负责；这里只处理「格式串演示」
    # 这种必须区分对待的行——引号里的日期要掩，右侧的 %Y-%m-%d 必须保留。
    '190': [
        # time data '2026-12-08' does not match format '%Y-%m-%d'
        (re.compile(r"(?<=') \d{4}-\d{2}-\d{2}(?=')"), '<DATE>'),
        # 时长字符串 "1h30m15s" 里的 30m 不是耗时统计，别被 <TIME> 吃掉
        (re.compile(r'\d+h\d+m\d+s'), '<DURATION>'),
    ],
    # 189 的 API Key 长度是随 sklearn 风格生成器变的，只此题出现
    '189': [
        (re.compile(r'(长度\s+)\d+'), r'\1<RAND>'),
    ],
}

# 不参与输出比对的示例（依赖 tkinter、无法在无人值守环境运行）
# 注意：098 是「磁盘写入II」，纯文件读写题，不在此列（曾误入）
SKIP_CASES = {'056', '057', '058', '059', '063', '064', '065'}


def normalize(text):
    """去掉行尾空白与结尾空行，其余保留。"""
    lines = [ln.rstrip() for ln in text.replace('\r\n', '\n').split('\n')]
    while lines and lines[-1] == '':
        lines.pop()
    return lines


def _sort_set_literal(match):
    """把 {..} / frozenset({..}) 里的元素按字面排序，抹平哈希随机化带来的顺序差异。"""
    head, body, tail = match.group(1), match.group(2), match.group(3)
    if not body.strip():
        return match.group(0)
    depth = 0
    parts, buf = [], ''
    for ch in body:
        if ch in '{[(':
            depth += 1
        elif ch in '}])':
            depth -= 1
        if ch == ',' and depth == 0:
            parts.append(buf)
            buf = ''
        else:
            buf += ch
    parts.append(buf)
    parts = [p.strip() for p in parts if p.strip()]
    if len(parts) < 2:
        return match.group(0)
    return head + ', '.join(sorted(parts)) + tail


# 只对「日期会跟着今天漂」的题启用：把纯日期与中文日期掩成占位符。
# 190 这类以日期本身为教学内容的题不在其中，改由 NOTE_MASKS 精细处理。
DATE_MASK_CASES = {
    '010', '016', '091', '190',
}
DATE_PATTERNS = [
    (re.compile(r'\d{4} 年 \d{1,2} 月 \d{1,2} 日'), '<CN-DATE>'),
    (re.compile(r'(?<![\w-])\d{4}-\d{2}-\d{2}(?![\w-])'), '<DATE>'),
]


def mask_line(line):
    """把一行里随时间/环境变化的片段替换成占位符。"""
    for pattern, repl in MASK_PATTERNS:
        line = pattern.sub(repl, line)
    line = _SET_LITERAL.sub(_sort_set_literal, line)
    return line


def _collapse_spaces(line):
    """占位符长度与被替换值不同，表格对齐用的连续空格会变。

    把行内 2 个以上空格压成 1 个再比较；行首缩进必须保留，
    否则不同层级的行会被抹平。仅在整行完成所有掩码后调用一次，
    这样各条规则引入的空格差异能被一次性吸收。
    """
    if '<' not in line or '>' not in line:
        return line
    stripped = line.lstrip(' ')
    indent = line[:len(line) - len(stripped)]
    return indent + re.sub(r'  +', ' ', stripped)


def mask_lines(lines, num=None):
    """对整段输出做归一化；num 用于套用该题专属的模式替换。

    顺序：通用掩码 → 日期掩码（仅部分题）→ 该题专属替换 → 空格收尾。
    收尾统一放最后，保证基准与实际的最终形态完全一致。
    """
    out = [mask_line(ln) for ln in lines]
    if (num or '') in DATE_MASK_CASES:
        for pattern, repl in DATE_PATTERNS:
            out = [pattern.sub(repl, ln) for ln in out]
    if (num or '') in RANDLIST_CASES:
        for pattern, repl in RANDLIST_PATTERNS:
            out = [pattern.sub(repl, ln) for ln in out]
    for pattern, repl in NOTE_MASKS.get(num or '', []):
        out = [pattern.sub(repl, ln) for ln in out]
    out = [_collapse_spaces(ln).rstrip() for ln in out]
    # <DROP> 是显式丢弃标记：平台差异导致行数不同时，用它抹平
    return [ln for ln in out if ln != '' and '<DROP>' not in ln]


def run_case(num, timeout=60):
    path = os.path.join(EXAMPLES_DIR, f'{num}.py')
    try:
        proc = subprocess.run(
            [sys.executable, f'{num}.py', '--demo'],
            capture_output=True, text=True, errors='replace',
            timeout=timeout, stdin=subprocess.DEVNULL, cwd=EXAMPLES_DIR,
        )
        return proc.returncode, proc.stdout or '', (proc.stderr or '').strip()
    except subprocess.TimeoutExpired:
        return 'TIMEOUT', '', ''


def check_case(num, verbose):
    """返回 (状态, 说明)。状态取 PASS / FAIL / SKIP。"""
    if num in SKIP_CASES:
        return 'SKIP', '不比对（依赖图形库）'

    rc, out, err = run_case(num, TIMEOUT)
    if rc == 'TIMEOUT':
        return 'FAIL', f'运行超时（>{TIMEOUT}s，可用 --timeout 调整）'
    if rc != 0:
        tail = err.splitlines()[-1] if err else ''
        return 'FAIL', f'退出码 {rc}: {tail[:100]}'

    # 正则模式类
    if num in PATTERN_CASES:
        lines = normalize(out)
        patterns = PATTERN_CASES[num]
        if len(lines) != len(patterns):
            return 'FAIL', f'输出 {len(lines)} 行，期望 {len(patterns)} 行'
        for i, (line, pat) in enumerate(zip(lines, patterns)):
            if not re.match(pat, line):
                return 'FAIL', f'第 {i + 1} 行不匹配 {pat!r}: {line!r}'
        return 'PASS', '正则匹配通过'

    # 完整输出比对（先做归一化，屏蔽耗时/地址/时间等易变片段）
    expected_path = os.path.join(EXPECTED_DIR, f'{num}.txt')
    if not os.path.exists(expected_path):
        return 'FAIL', '缺少期望值文件'
    with open(expected_path, encoding='utf-8') as fp:
        expected = mask_lines(normalize(fp.read()), num)
    actual = mask_lines(normalize(out), num)

    if expected == actual:
        return 'PASS', ''

    if verbose:
        detail = []
        for i in range(max(len(expected), len(actual))):
            e = expected[i] if i < len(expected) else '<无>'
            a = actual[i] if i < len(actual) else '<无>'
            if e != a:
                detail.append(f'      第{i + 1}行 期望={e!r} 实际={a!r}')
        return 'FAIL', '输出不一致\n' + '\n'.join(detail[:8])
    return 'FAIL', f'输出不一致（期望 {len(expected)} 行，实际 {len(actual)} 行）'


def update_case(num):
    """把当前实际输出写入期望值文件，供人工复核后使用。

    写入的是**已归一化**的输出：这样期望值里不会残留本次运行的耗时、
    临时路径等噪声，后续比对才稳定。
    """
    rc, out, err = run_case(num, TIMEOUT)
    if rc != 0:
        return f'跳过 {num}：运行失败，不写入期望值'
    os.makedirs(EXPECTED_DIR, exist_ok=True)
    path = os.path.join(EXPECTED_DIR, f'{num}.txt')
    with open(path, 'w', encoding='utf-8', newline='\n') as fp:
        fp.write('\n'.join(mask_lines(normalize(out), num)) + '\n')
    return f'已更新 {num} -> {path}'


def main():
    global TIMEOUT
    parser = argparse.ArgumentParser(description=f'Python {TOTAL_CASES} 例断言测试')
    parser.add_argument('cases', nargs='*', help='只测指定编号')
    parser.add_argument('--update', action='store_true', help='重写期望值（需人工复核）')
    parser.add_argument('--range', nargs=2, type=int, metavar=('START', 'END'),
                        help='只测某个编号区间，如 --range 101 150')
    parser.add_argument('-v', '--verbose', action='store_true', help='显示差异明细')
    parser.add_argument('--timeout', type=float, default=TIMEOUT,
                        help='单题超时秒数（默认 %(default)s）')
    args = parser.parse_args()

    TIMEOUT = args.timeout

    if args.cases:
        numbers = [n.zfill(3) for n in args.cases]
    elif args.range:
        start, end = args.range
        numbers = [f'{i:03d}' for i in range(start, end + 1)]
    else:
        numbers = [f'{i:03d}' for i in range(1, TOTAL_CASES + 1)]

    if args.update:
        os.makedirs(EXPECTED_DIR, exist_ok=True)
        for num in numbers:
            print(update_case(num))
        return 0

    tally = {'PASS': 0, 'FAIL': 0, 'SKIP': 0}
    failures = []
    for num in numbers:
        status, note = check_case(num, args.verbose)
        tally[status] += 1
        mark = {'PASS': 'ok  ', 'FAIL': 'FAIL', 'SKIP': 'skip'}[status]
        print(f'{num} {mark} {note if note else ""}')
        if status == 'FAIL':
            failures.append(num)

    print('-' * 56)
    print(f'合计 {len(numbers)}：通过 {tally["PASS"]}，失败 {tally["FAIL"]}，跳过 {tally["SKIP"]}')
    if failures:
        print('失败用例:', ' '.join(failures))
    return 0 if tally['FAIL'] == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
