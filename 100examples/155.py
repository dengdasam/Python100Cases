# 题目：遍历目录与生成目录树
# os.walk 是自底向上/自上向下的生成器，pathlib 的 rglob 更现代。
# 真正实用的功能往往是「带过滤的遍历 + 统计 + 友好输出」。

import os
import tempfile
from pathlib import Path

# 常见的无需遍历的目录
SKIP_DIRS = {'.git', '__pycache__', 'node_modules', '.venv', 'venv', '.idea'}


def human_size(n):
    """把字节数转成人类可读，注意 1024 进制与单位选择。"""
    for unit in ('B', 'KB', 'MB', 'GB', 'TB'):
        if n < 1024 or unit == 'TB':
            return f'{n:.1f} {unit}' if unit != 'B' else f'{int(n)} B'
        n /= 1024


def walk_filtered(root, skip_dirs=SKIP_DIRS, exts=None, max_depth=None):
    """带深度限制与后缀过滤的遍历，返回 [(相对路径, 字节数)]。"""
    root = Path(root)
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        cur = Path(dirpath)
        depth = len(cur.relative_to(root).parts)
        # 原地修改 dirnames 才能真正阻止 os.walk 进入这些目录
        dirnames[:] = [d for d in dirnames if d not in skip_dirs]
        if max_depth is not None and depth >= max_depth:
            dirnames[:] = []
        for f in filenames:
            if exts and Path(f).suffix.lower() not in exts:
                continue
            p = cur / f
            try:
                out.append((str(p.relative_to(root)).replace(os.sep, '/'), p.stat().st_size))
            except OSError:
                pass          # 断链的符号链接等
    return out


def build_tree(root, prefix='', max_depth=3, _depth=0):
    """生成类似 tree 命令的字符串列表。"""
    root = Path(root)
    entries = sorted(root.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
    entries = [e for e in entries if e.name not in SKIP_DIRS]
    lines = []
    for i, e in enumerate(entries):
        last = i == len(entries) - 1
        connector = '└── ' if last else '├── '
        suffix = '/' if e.is_dir() else ''
        lines.append(f'{prefix}{connector}{e.name}{suffix}')
        if e.is_dir() and _depth + 1 < max_depth:
            extension = '    ' if last else '│   '
            lines.extend(build_tree(e, prefix + extension, max_depth, _depth + 1))
    return lines


def dir_summary(root):
    """按后缀统计：文件数、总大小。"""
    stats = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for f in filenames:
            ext = Path(f).suffix.lower() or '(无后缀)'
            p = Path(dirpath) / f
            try:
                size = p.stat().st_size
            except OSError:
                continue
            cnt, total = stats.get(ext, (0, 0))
            stats[ext] = (cnt + 1, total + size)
    return dict(sorted(stats.items(), key=lambda kv: -kv[1][1]))


def find_duplicates_by_size(root):
    """先按大小分组，只对大小相同的才做内容比对，少量读文件。"""
    import hashlib
    by_size = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for f in filenames:
            p = Path(dirpath) / f
            try:
                sz = p.stat().st_size
            except OSError:
                continue
            by_size.setdefault(sz, []).append(p)

    dups = []
    for sz, paths in by_size.items():
        if len(paths) < 2:
            continue
        by_hash = {}
        for p in paths:
            h = hashlib.md5(p.read_bytes()).hexdigest()
            by_hash.setdefault(h, []).append(p.name)
        for h, names in by_hash.items():
            if len(names) > 1:
                dups.append((sz, names))
    return dups


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as td:
        root = Path(td) / 'demo'
        # 造一棵有层次的目录
        # 键是相对 root 的路径（root 已经是 .../demo，别再重复写 demo/）
        structure = {
            'README.md': '# demo',
            'main.py': 'print(1)',
            'utils.py': 'pass',
            'data/a.csv': 'a,b\n1,2',
            'data/b.csv': 'a,b\n3,4',
            'data/sub/c.csv': 'x,y\n5,6',
            'img/logo.png': 'fake',
            'img/big.png': 'fake',
            '.git/config': '[core]',
            '__pycache__/x.pyc': 'bin',
            'copy_of_main.py': 'print(1)',      # 与 main.py 内容相同
        }
        for rel, content in structure.items():
            p = root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding='utf-8')

        print('=== 目录树 ===')
        print('demo/')
        for line in build_tree(root, max_depth=4):
            print(line)
        print()

        print('=== 目录树（限深 2，.git 与 __pycache__ 已被跳过）===')
        print('demo/')
        for line in build_tree(root, max_depth=2):
            print(line)
        print()

        print('=== 全部文件（含隐藏目录）===')
        files = walk_filtered(root, skip_dirs=set())
        print('  共', len(files), '个文件')
        for path, size in files:
            print(f'  {path:32} {human_size(size)}')
        print()

        print('=== 跳过常见目录后 ===')
        files2 = walk_filtered(root)
        print('  共', len(files2), '个文件，跳过 .git 与 __pycache__')
        print()

        print('=== 只找 .py 文件 ===')
        for path, size in walk_filtered(root, exts={'.py'}):
            print(f'  {path} ({human_size(size)})')
        print()

        print('=== 限制深度为 1（只看顶层）===')
        for path, size in walk_filtered(root, max_depth=1):
            print(f'  {path}')
        print()

        print('=== 按后缀统计 ===')
        for ext, (cnt, total) in dir_summary(root).items():
            print(f'  {ext:12} {cnt:2} 个，共 {human_size(total)}')
        print()

        print('=== 内容重复的文件 ===')
        for size, names in find_duplicates_by_size(root):
            print(f'  {human_size(size):8} 重复: {names}')
        print()

        print('=== 人类可读大小换算 ===')
        for n in (0, 1, 1023, 1024, 1536, 1048576, 5 * 1024 ** 3):
            print(f'  {n:>12} -> {human_size(n)}')
