#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Python100Cases 示例批量校验脚本。

逐个运行 100examples 下的示例，记录退出码 / 输出行数 / 耗时 / 报错摘要。
交互式示例统一带 `--demo` 参数运行（使用脚本内置的示例输入）。

用法:
    python run_all.py               # 全部跑一遍
    python run_all.py 001 072 200   # 只跑指定编号
    python run_all.py --range 101 150  # 只跑某个区间
    python run_all.py --timeout 30  # 调整单个示例超时（秒，默认 20）
    python run_all.py --report      # 结果另存为 report.json

超时阈值说明:
    默认 20 秒而非更短，是因为有若干题本身就要跑几秒到十几秒：
      200  线程/协程实测（大量 sleep 与 GIL 压测）  本机约 4.6s
      009/010  循环里 sleep(1)                      各约 4.3s
      178  队列与 OrderedDict 演示                  约 2.8s
    旧默认值 6 秒在较慢的机器或 CI 上会把这几题误判成超时。
"""
import argparse
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES_DIR = os.path.join(HERE, '100examples')

TOTAL_CASES = 200

# 需要图形界面的示例：无 tkinter 时会被脚本自身识别并跳过
# 注意：098 是「磁盘写入II」，纯文件读写题，不在此列（曾误入）
GUI_CASES = {'056', '057', '058', '059', '063', '064', '065'}


def run_one(num, timeout):
    path = os.path.join(EXAMPLES_DIR, f'{num}.py')
    started = time.perf_counter()
    try:
        proc = subprocess.run(
            [sys.executable, path, '--demo'],
            capture_output=True, text=True, errors='replace',
            timeout=timeout, stdin=subprocess.DEVNULL, cwd=EXAMPLES_DIR,
        )
        elapsed = time.perf_counter() - started
        stderr = (proc.stderr or '').strip()
        last_err = stderr.splitlines()[-1] if stderr else ''
        skipped = '[跳过]' in (proc.stdout or '')
        return {
            'case': num,
            'status': 'SKIP' if skipped else ('OK' if proc.returncode == 0 else 'FAIL'),
            'exit': proc.returncode,
            'lines': len((proc.stdout or '').splitlines()),
            'seconds': round(elapsed, 3),
            'error': last_err[:160],
        }
    except subprocess.TimeoutExpired:
        return {'case': num, 'status': 'TIMEOUT', 'exit': -1, 'lines': 0,
                'seconds': round(time.perf_counter() - started, 3), 'error': ''}


def main():
    parser = argparse.ArgumentParser(description=f'批量校验 Python {TOTAL_CASES} 例')
    parser.add_argument('cases', nargs='*', help='只运行指定编号，如 001 072')
    parser.add_argument('--range', nargs=2, type=int, metavar=('START', 'END'),
                        help='只运行某个编号区间，如 --range 101 150')
    parser.add_argument('--timeout', type=float, default=20.0,
                        help='单个示例超时秒数（默认 20，见文件头说明）')
    parser.add_argument('--report', action='store_true', help='输出 report.json')
    args = parser.parse_args()

    if args.cases:
        numbers = [n.zfill(3) for n in args.cases]
    elif args.range:
        start, end = args.range
        numbers = [f'{i:03d}' for i in range(start, end + 1)]
    else:
        numbers = [f'{i:03d}' for i in range(1, TOTAL_CASES + 1)]

    rows = [run_one(n, args.timeout) for n in numbers]

    summary = {'OK': 0, 'SKIP': 0, 'FAIL': 0, 'TIMEOUT': 0}
    for row in rows:
        summary[row['status']] += 1

    width = 60
    print('=' * width)
    print(f'{"编号":<6}{"状态":<9}{"退出码":<8}{"输出行":<8}{"耗时(s)":<10}报错')
    print('-' * width)
    for row in rows:
        print(f'{row["case"]:<6}{row["status"]:<9}{row["exit"]:<8}'
              f'{row["lines"]:<8}{row["seconds"]:<10.3f}{row["error"]}')
    print('-' * width)
    total = len(rows)
    print(f'合计 {total} 个示例：通过 {summary["OK"]}，跳过 {summary["SKIP"]}，'
          f'失败 {summary["FAIL"]}，超时 {summary["TIMEOUT"]}')

    if args.report:
        out = os.path.join(HERE, 'report.json')
        with open(out, 'w', encoding='utf-8') as fp:
            json.dump({'python': sys.version.split()[0], 'summary': summary,
                       'cases': rows}, fp, ensure_ascii=False, indent=2)
        print(f'报告已写入 {out}')

    return 0 if summary['FAIL'] == 0 and summary['TIMEOUT'] == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
