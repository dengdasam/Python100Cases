# 题目：文本差异比较（difflib）
# difflib 是标准库里的"迷你 diff"，能做的事比想象中多：
#   - 行级差异（类似 git diff）
#   - 字符级差异（找出改了哪几个字）
#   - 相似度打分（做模糊匹配）
#   - 从候选列表里找最像的一项（做纠错提示）

import difflib


OLD = """def process(items):
    result = []
    for item in items:
        if item > 0:
            result.append(item)
    return result
"""

NEW = """def process(items, limit=None):
    result = []
    for item in items:
        if item > 0 and (limit is None or len(result) < limit):
            result.append(item)
    return result
"""

A = """第一行：项目说明
第二行：安装方法
第三行：使用方法
第四行：常见问题
第五行：许可证
"""

B = """第一行：项目说明
第二行：安装步骤
第三行：使用方法
第四行：常见问题
第五行：许可证
第六行：致谢
"""


def unified_diff(a, b, name_a='old', name_b='new', context=2):
    """类似 diff -u 的输出。"""
    la = a.splitlines(keepends=True)
    lb = b.splitlines(keepends=True)
    return list(difflib.unified_diff(la, lb, fromfile=name_a, tofile=name_b,
                                     n=context))


def diff_stats(a, b):
    """统计：相同行数、新增、删除、修改。"""
    la = a.splitlines()
    lb = b.splitlines()
    sm = difflib.SequenceMatcher(None, la, lb)
    stats = {'相同': 0, '新增': 0, '删除': 0, '修改': 0}
    changes = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            stats['相同'] += i2 - i1
        elif tag == 'insert':
            stats['新增'] += j2 - j1
            changes.append(f'+ 第 {j1 + 1} 行起新增 {j2 - j1} 行: {lb[j1:j2]}')
        elif tag == 'delete':
            stats['删除'] += i2 - i1
            changes.append(f'- 第 {i1 + 1} 行起删除 {i2 - i1} 行: {la[i1:i2]}')
        else:
            stats['修改'] += max(i2 - i1, j2 - j1)
            changes.append(f'~ 第 {i1 + 1} 行改: {la[i1:i2]} -> {lb[j1:j2]}')
    return stats, changes


def char_diff(a, b):
    """字符级差异，能精确定位改了哪几个字。"""
    sm = difflib.SequenceMatcher(None, a, b)
    parts = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            parts.append(a[i1:i2])
        elif tag == 'replace':
            parts.append(f'[{a[i1:i2]}→{b[j1:j2]}]')
        elif tag == 'delete':
            parts.append(f'[−{a[i1:i2]}]')
        else:
            parts.append(f'[+{b[j1:j2]}]')
    return ''.join(parts)


def similarity(a, b):
    """相似度 0~1。注意它是基于「序列匹配块」估算的，不是编辑距离。"""
    return round(difflib.SequenceMatcher(None, a, b).ratio(), 4)


def closest_word(word, candidates):
    """拼写纠错：从候选里找最接近的。"""
    m = difflib.get_close_matches(word, candidates, n=3, cutoff=0.5)
    return m


def context_diff(a, b):
    """上下文的另一种风格（适合 patch 文件）。"""
    la, lb = a.splitlines(), b.splitlines()
    return list(difflib.context_diff(la, lb, fromfile='a', tofile='b', n=1))


def merge_lines(base, a, b):
    """三方合并：base 是共同祖先，a/b 是两个分支。
    返回 (合并结果, 是否有冲突)。"""
    la, lb_ = base.splitlines(), a.splitlines()
    # 简化实现：只演示思路——真实三方合并要用 diff3 算法
    m = difflib.SequenceMatcher(None, lb_, b.splitlines())
    merged = []
    conflict = False
    for tag, i1, i2, j1, j2 in m.get_opcodes():
        if tag == 'equal':
            merged.extend(lb_[i1:i2])
        elif tag == 'replace':
            conflict = True
            merged.append('<<<<<<< a')
            merged.extend(lb_[i1:i2])
            merged.append('=======')
            merged.extend(b.splitlines()[j1:j2])
            merged.append('>>>>>>> b')
        elif tag == 'insert':
            merged.extend(b.splitlines()[j1:j2])
    return '\n'.join(merged), conflict


if __name__ == '__main__':
    print('=== 行级差异（unified diff 风格）===')
    for line in unified_diff(A, B, 'v1.txt', 'v2.txt', context=1):
        print('  ' + line.rstrip('\n'))
    print()

    print('=== 统计 ===')
    stats, changes = diff_stats(A, B)
    print('  ', stats)
    for c in changes:
        print('  ' + c)
    print()

    print('=== 代码差异 ===')
    print('  相似度:', similarity(OLD, NEW))
    for line in unified_diff(OLD, NEW, 'process.py', 'process.py', context=0)[2:]:
        print('  ' + line.rstrip('\n'))
    print()

    print('=== 字符级差异 ===')
    pairs = [
        ('kitten', 'sitting'),
        ('hello world', 'hello World'),
        ('2026-12-07', '2026-12-08'),
        ('Python100Cases', 'Python100Examples'),
    ]
    for a, b in pairs:
        print(f'  {a!r:20} -> {b!r:20}')
        print(f'    {char_diff(a, b)}')
    print()

    print('=== 相似度打分 ===')
    tests = [
        ('python', 'python'), ('python', 'pyhton'),
        ('python', 'java'), ('python', 'Python'),
        ('abc', ''), ('abc', 'xyz'),
    ]
    for a, b in tests:
        print(f'  {a!r:10} vs {b!r:10} -> {similarity(a, b)}')
    print('  注意：python vs pyhton 相似度高达 0.833，因为它们错位后仍有大量共同子序列')
    print()

    print('=== 拼写纠错 ===')
    vocab = ['python', 'javascript', 'typescript', 'golang', 'rust',
             'java', 'ruby', 'swift', 'kotlin']
    for w in ['pyhton', 'javascrpt', 'glnag', 'rustt', 'perl']:
        print(f'  {w:12} -> {closest_word(w, vocab)}')
    print()

    print('=== 从一组文件里找最相似的（版本猜测）===')
    files = ['report_v1.txt', 'report_v2.txt', 'summary_v1.txt',
             'report_final.txt', 'readme.md']
    print('  目标 "report_v3.txt" ->', closest_word('report_v3.txt', files))
    print()

    print('=== 三方合并（简化的冲突标记）===')
    base = 'a\nb\nc'
    left = 'a\nB-left\nc'
    right = 'a\nB-right\nc'
    merged, conflict = merge_lines(base, left, right)
    print('  是否有冲突:', conflict)
    for line in merged.splitlines():
        print('    ' + line)
    print()

    print('=== HtmlDiff（生成带高亮的对比 HTML）===')
    h = difflib.HtmlDiff(wrapcolumn=60)
    html = h.make_table(A.splitlines(), B.splitlines(),
                        fromdesc='旧版', todesc='新版', context=True)
    print('  生成的 HTML 片段长度:', len(html), '字符')
    print('  前 3 行:')
    for line in html.splitlines()[:3]:
        print('    ' + line.strip()[:80])
