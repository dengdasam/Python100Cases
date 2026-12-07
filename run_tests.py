#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Python100Cases 断言测试。

对每个示例运行 `--demo`，把实际输出与 tests/expected/*.txt 中的期望值比对。
与 run_all.py 的区别：
    run_all.py  —— 只检查「能不能跑起来」（退出码 / 超时）
    run_tests.py —— 检查「结果对不对」（输出内容逐行比对）

用法:
    python run_tests.py               # 测试全部
    python run_tests.py 003 069 080   # 只测指定题目
    python run_tests.py --update 003  # 用当前实际输出重写期望值（人工确认后再用）
    python run_tests.py -v            # 显示差异明细
"""
import argparse
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES_DIR = os.path.join(HERE, '100examples')
EXPECTED_DIR = os.path.join(HERE, 'tests', 'expected')

# 输出不确定的示例：不比对完整输出，只用正则校验每一行的格式
# 值为「每行应匹配的正则」列表；用 'repeat' 表示该正则重复匹配任意多行
TIME_FMT = r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$'
PATTERN_CASES = {
    # 暂停/时间类：循环 4 次，每次一行
    '009': [r'^\d+$'] * 4,
    '010': [TIME_FMT] * 4,
    # 日期类：今天 / 指定日期(2333-02-03) / dd/mm/yyyy / 指定日期(1111-02-03 换算成 1133)
    '016': [r'^\d{4}-\d{2}-\d{2}$'] * 2 + [r'^\d{2}/\d{2}/\d{4}$'] + [r'^\d{4}-\d{2}-\d{2}$'],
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

# 不参与输出比对的示例（依赖 tkinter、或只写文件无输出）
SKIP_CASES = {'056', '057', '058', '059', '063', '064', '065', '098'}


def normalize(text):
    """去掉行尾空白与结尾空行，其余保留。"""
    lines = [ln.rstrip() for ln in text.replace('\r\n', '\n').split('\n')]
    while lines and lines[-1] == '':
        lines.pop()
    return lines


def run_case(num, timeout=25):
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
        return 'SKIP', '不比对（依赖图形库或无输出）'

    rc, out, err = run_case(num)
    if rc == 'TIMEOUT':
        return 'FAIL', '运行超时'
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

    # 完整输出比对
    expected_path = os.path.join(EXPECTED_DIR, f'{num}.txt')
    if not os.path.exists(expected_path):
        return 'FAIL', '缺少期望值文件'
    with open(expected_path, encoding='utf-8') as fp:
        expected = normalize(fp.read())
    actual = normalize(out)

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
    """把当前实际输出写入期望值文件，供人工复核后使用。"""
    rc, out, err = run_case(num)
    if rc != 0:
        return f'跳过 {num}：运行失败，不写入期望值'
    os.makedirs(EXPECTED_DIR, exist_ok=True)
    path = os.path.join(EXPECTED_DIR, f'{num}.txt')
    with open(path, 'w', encoding='utf-8', newline='\n') as fp:
        fp.write('\n'.join(normalize(out)) + '\n')
    return f'已更新 {num} -> {path}'


def main():
    parser = argparse.ArgumentParser(description='Python 100 例断言测试')
    parser.add_argument('cases', nargs='*', help='只测指定编号')
    parser.add_argument('--update', action='store_true', help='重写期望值（需人工复核）')
    parser.add_argument('-v', '--verbose', action='store_true', help='显示差异明细')
    args = parser.parse_args()

    numbers = [n.zfill(3) for n in args.cases] if args.cases else [f'{i:03d}' for i in range(1, 101)]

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
