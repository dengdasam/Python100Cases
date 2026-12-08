# 题目：文件去重与内容比对
# 判断两个文件是否相同，有四个层次，从快到慢：
#   1. 路径相同           -> 同一文件
#   2. 大小不同           -> 一定不同（最快排除）
#   3. 抽样比对（头尾各 4KB）-> 概率排除，用于大量文件快速初筛
#   4. 全文件哈希         -> 确定相同（MD5 够了，不做安全用途不用 SHA256）
#
# 重要：哈希只能证明「不不同」，不能证明「相同」——理论上有碰撞。
# 但对文件去重这种场景，MD5 碰撞概率可以忽略。

import hashlib
import os
from pathlib import Path
import tempfile


def file_hash(path, chunk=1 << 20, algo='md5'):
    """分块读，避免大文件一次吃满内存。"""
    h = hashlib.new(algo)
    with open(path, 'rb') as f:
        while True:
            block = f.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def quick_diff(a, b, sample=4096):
    """快速排除：大小不同 / 头尾抽样不同，直接判定不同。
    返回 (是否可能相同, 原因)。"""
    sa, sb = os.path.getsize(a), os.path.getsize(b)
    if sa != sb:
        return False, f'大小不同 ({sa} vs {sb})'
    with open(a, 'rb') as fa, open(b, 'rb') as fb:
        if fa.read(sample) != fb.read(sample):
            return False, '头部不同'
        if sa > sample * 2:
            fa.seek(-sample, 2)
            fb.seek(-sample, 2)
            if fa.read(sample) != fb.read(sample):
                return False, '尾部不同'
    return True, '头尾抽样一致，需进一步确认'


def compare(a, b):
    """完整比对流程，返回结论字符串。"""
    if os.path.abspath(a) == os.path.abspath(b):
        return '同一个文件'
    possible, reason = quick_diff(a, b)
    if not possible:
        return f'不同（{reason}）'
    ha, hb = file_hash(a), file_hash(b)
    if ha == hb:
        return f'相同（MD5 {ha[:12]}...）'
    return '不同（头尾相同但内容有差异）'


def dedupe_folder(folder):
    """按「大小分组 -> 哈希」两级策略找重复，避免对全部文件都算哈希。"""
    by_size = {}
    for p in sorted(Path(folder).rglob('*')):
        if p.is_file():
            by_size.setdefault(p.stat().st_size, []).append(p)

    groups = []
    hashes = 0
    for size, files in by_size.items():
        if len(files) < 2:
            continue
        by_hash = {}
        for f in files:
            h = file_hash(f)
            hashes += 1
            by_hash.setdefault(h, []).append(f)
        for h, fs in by_hash.items():
            if len(fs) > 1:
                groups.append((size, h, fs))
    return groups, hashes


def diff_lines(a, b, context=0):
    """文本行级差异，返回统计和前三处差异。"""
    import difflib
    la = Path(a).read_text(encoding='utf-8', errors='replace').splitlines()
    lb = Path(b).read_text(encoding='utf-8', errors='replace').splitlines()
    sm = difflib.SequenceMatcher(None, la, lb)
    ops = [op for op in sm.get_opcodes() if op[0] != 'equal']
    details = []
    for tag, i1, i2, j1, j2 in ops[:3]:
        if tag == 'replace':
            details.append(f'第 {i1 + 1} 行改: {la[i1]!r} -> {lb[j1]!r}')
        elif tag == 'delete':
            details.append(f'第 {i1 + 1} 行删: {la[i1]!r}')
        else:
            details.append(f'第 {j1 + 1} 行增: {lb[j1]!r}')
    return {'相似度': round(sm.ratio(), 3), '差异块数': len(ops)}, details


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as td:
        d = Path(td) / 'files'
        d.mkdir()
        # 情况 1：完全相同
        (d / 'a.txt').write_text('same content here', encoding='utf-8')
        (d / 'a_copy.txt').write_text('same content here', encoding='utf-8')
        # 情况 2：大小相同但内容不同
        (d / 'b.txt').write_text('AAAA content here', encoding='utf-8')
        (d / 'c.txt').write_text('BBBB content here', encoding='utf-8')
        # 情况 3：大小差异很大
        (d / 'big.txt').write_text('x' * 20000, encoding='utf-8')
        (d / 'small.txt').write_text('x', encoding='utf-8')
        # 情况 4：大文件，仅尾部不同（用来验证抽样阶段会漏过）
        head = 'y' * 10000
        (d / 'long1.txt').write_text(head + 'END-1', encoding='utf-8')
        (d / 'long2.txt').write_text(head + 'END-2', encoding='utf-8')

        print('=== 逐对比较 ===')
        pairs = [
            ('a.txt', 'a_copy.txt'),
            ('b.txt', 'c.txt'),
            ('big.txt', 'small.txt'),
            ('long1.txt', 'long2.txt'),
            ('a.txt', 'a.txt'),
        ]
        for x, y in pairs:
            print(f'  {x:12} vs {y:12}: {compare(d / x, d / y)}')
        print()

        print('=== 抽样比对单独看（能证明"不同"，不能证明"相同"）===')
        for x, y in [('b.txt', 'c.txt'), ('long1.txt', 'long2.txt'), ('a.txt', 'a_copy.txt')]:
            possible, reason = quick_diff(d / x, d / y)
            print(f'  {x:12} vs {y:12}: 可能相同={possible}, 原因={reason}')
        print('  long1/long2 头尾都相同，抽样无法分辨，必须全文件哈希')
        print()

        print('=== 哈希值 ===')
        for name in ('a.txt', 'a_copy.txt', 'long1.txt', 'long2.txt'):
            print(f'  {name:12} {file_hash(d / name)}')
        print()

        print('=== 整个目录去重 ===')
        groups, hashes = dedupe_folder(d)
        total = sum(1 for p in d.rglob('*') if p.is_file())
        print(f'  共 {total} 个文件，实际计算了 {hashes} 次哈希（只对大小相同的才算）')
        for size, h, files in groups:
            names = [f.name for f in files]
            print(f'  {size:6} 字节  {h[:12]}  ->  {names}')
        print('  注意 big.txt 与 small.txt 大小不同，直接被排除，没算哈希')
        print()

        print('=== 文本行级差异 ===')
        f1 = d / 'v1.txt'
        f2 = d / 'v2.txt'
        f1.write_text('第一行\n第二行\n第三行\n第四行\n', encoding='utf-8')
        f2.write_text('第一行\n第二行改了\n第三行\n新增一行\n第四行\n', encoding='utf-8')
        stats, details = diff_lines(f1, f2)
        print('  统计:', stats)
        for line in details:
            print('  ' + line)
    print()

    print('=== 哈希算法对比 ===')
    print('  MD5     最快，够用（去重、缓存键）')
    print('  SHA1    已被证明可碰撞，不要再用于安全场景')
    print('  SHA256  安全用途、数字签名')
    print('  BLAKE2b 比 SHA256 更快，Python 内置支持')
    data = b'demo data for hashing'
    for algo in ('md5', 'sha1', 'sha256', 'blake2b'):
        print(f'  {algo:8} {hashlib.new(algo, data).hexdigest()[:32]}...')
