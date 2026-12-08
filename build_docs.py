#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 100examples/ 与 tests/expected/ 生成 docs/ 章节文档。

设计要点：
  · 源码从脚本原文件直接读取，保证与可运行代码逐字一致（文档不会与脚本漂移）
  · 运行结果取自 tests/expected/，即断言测试用的同一份基线
  · 题头解析 `实例NNN：标题` 与 `题目：` / `程序分析：` 两段

用法:
    python build_docs.py            # 生成 101~200 对应的 4 章
    python build_docs.py --check    # 只校验文档是否与源码同步，不写文件
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES_DIR = os.path.join(HERE, '100examples')
EXPECTED_DIR = os.path.join(HERE, 'tests', 'expected')
DOCS_DIR = os.path.join(HERE, 'docs')

# 101~200 的分章方案：章节文件名 -> (标题, 编号区间)
CHAPTERS = [
    ('12-现代Python特性', '现代 Python 特性', range(101, 126)),
    ('13-算法与数据结构', '算法与数据结构', range(126, 151)),
    ('14-实用工具脚本', '实用工具脚本', range(151, 176)),
    ('15-标准库专题', '标准库专题', range(176, 201)),
]

# 依赖图形库、无可比对输出的题，文档里说明而不贴运行结果
NO_OUTPUT = {'098'}


def parse_header(num):
    """从脚本头部提取「标题 / 题目 / 程序分析」。

    实际脚本里出现过四种题头写法，统一归到三个字段：
        A) # 实例101：f-string 格式化大全     # 题目：...    # 程序分析：...
        B) # 题目：Counter 计数器            ← 首行即标题，续行是分析
        C) # 题目：单调栈——下一个更大元素      ← 首行标题，续行是分析
        D) \"\"\"182. itertools 累加与压缩 / 知识点：... \"\"\"

    规则：
      · 「实例NNN：xxx」或首个「题目：xxx」里的 xxx 作标题
      · 若首行就是「题目：」，其后的注释（非「程序分析：」引导）统一归入分析
      · 「程序分析：」「知识点：」标记之后的内容也归入分析
    """
    path = os.path.join(EXAMPLES_DIR, f'{num}.py')
    with open(path, encoding='utf-8') as fp:
        text = fp.read()
    lines = text.splitlines()

    title, question, analysis = '', '', ''
    buf_title, buf_q, buf_a = [], [], []
    seen_first = False      # 是否已处理首个有效题头行
    in_doc = False          # 是否在 docstring 题头中

    for ln in lines[:45]:
        s = ln.strip()
        if not s:
            continue
        if s.startswith('"""') or s.startswith("'''"):
            in_doc = True
            inner = s.strip('"\'').strip()
            if inner and not seen_first:
                buf_title.append(inner.split('\n')[0])
                seen_first = True
            elif inner and inner.endswith('"""'):
                in_doc = False
            continue
        if in_doc:
            if s.endswith('"""') or s.endswith("'''"):
                in_doc = False
                continue
            body = s
        elif s.startswith('#'):
            body = s.lstrip('#').strip()
        else:
            break
        if not body or body.startswith('-*-'):
            continue

        # 标题行：实例NNN：xxx / 题目：xxx
        m = re.match(r'^(?:实例\s*\d*|题目)\s*[:：]\s*(.*)$', body)
        if m and not seen_first:
            buf_title.append(m.group(1))
            seen_first = True
            continue

        # 已有标题后，再出现「题目：」应归入分析（不是新标题）
        if m and seen_first:
            buf_a.append(m.group(1))
            continue

        # 分析段标记
        m_a = re.match(r'^(?:程序分析|知识点|分析|说明)\s*[:：]\s*(.*)$', body)
        if m_a:
            buf_a.append(m_a.group(1))
            continue

        # 其余行：首行之后的所有补充说明都算分析
        if seen_first:
            buf_a.append(body)

    def join(buf):
        s = ' '.join(x.strip() for x in buf if x.strip())
        return re.sub(r'\s+', ' ', s).strip()

    title = join(buf_title)
    # 去掉 docstring 标题里的编号前缀："182. itertools 累加与压缩" -> "itertools 累加与压缩"
    title = re.sub(r'^\d+\s*[.、]\s*', '', title)
    analysis = join(buf_a)
    return title, question, analysis, lines


def strip_header(lines):
    """去掉文件头的题注注释与 coding 声明，返回纯代码。"""
    out = []
    started = False
    for ln in lines:
        if not started:
            s = ln.strip()
            if s.startswith('# -*-') or s.startswith('#!') or s == '':
                continue
            if s.startswith('#'):
                continue
            started = True
        out.append(ln)
    while out and out[-1].strip() == '':
        out.pop()
    return out


def load_output(num):
    """读取断言基线作为实际运行结果。"""
    path = os.path.join(EXPECTED_DIR, f'{num}.txt')
    if not os.path.exists(path):
        return None
    with open(path, encoding='utf-8') as fp:
        return fp.read().rstrip('\n')


def render_case(num):
    title, question, analysis, lines = parse_header(num)
    parts = [f'## 实例{num}：{title}', '']
    if question:
        parts.append(f'**题目：**{question}')
        parts.append('')
    if analysis:
        parts.append(f'**程序分析：**{analysis}')
        parts.append('')

    code = strip_header(lines)
    parts.append('```python')
    parts.extend(code)
    parts.append('```')
    parts.append('')

    out = None if num in NO_OUTPUT else load_output(num)
    if out:
        parts.append('运行结果：')
        parts.append('')
        parts.append('```text')
        parts.extend(out.splitlines())
        parts.append('```')
        parts.append('')
    elif num in NO_OUTPUT:
        parts.append('> 本题依赖图形环境（tkinter），在无图形界面的环境中会自动跳过。')
        parts.append('')

    parts.append('---')
    parts.append('')
    return '\n'.join(parts)


def render_chapter(chapter_file, chapter_title, nums):
    rows = []
    for n in nums:
        num = f'{n:03d}'
        title, *_ = parse_header(num)
        rows.append(f'| {num} | {title} | [查看](../100examples/{num}.py) |')

    head = [
        f'# {chapter_title}',
        '',
        f'> 本文件收录 {len(list(nums))} 道题目。完整索引见 [README](../README.md)。',
        '',
        '| 编号 | 题目 | 源码 |',
        '|:--:|:--|:--:|',
        *rows,
        '',
        '---',
        '',
        '',
    ]
    body = [render_case(f'{n:03d}') for n in nums]
    return '\n'.join(head) + '\n'.join(body)


def main():
    parser = argparse.ArgumentParser(description='生成 docs 分章文档')
    parser.add_argument('--check', action='store_true', help='只校验是否同步')
    args = parser.parse_args()

    os.makedirs(DOCS_DIR, exist_ok=True)
    stale = []
    for fname, title, rng in CHAPTERS:
        content = render_chapter(fname, title, rng)
        path = os.path.join(DOCS_DIR, f'{fname}.md')
        old = None
        if os.path.exists(path):
            with open(path, encoding='utf-8') as fp:
                old = fp.read()
        if old == content:
            print(f'同步 {fname}.md（{len(content)} 字节）')
            continue
        if args.check:
            stale.append(fname)
            continue
        with open(path, 'w', encoding='utf-8', newline='\n') as fp:
            fp.write(content)
        print(f'已写入 {fname}.md（{len(content)} 字节）')

    if stale:
        print('以下文档与源码不同步:', ' '.join(stale))
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
