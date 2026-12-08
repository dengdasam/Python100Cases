# -*- coding: utf-8 -*-
"""194. os.path vs pathlib

知识点：
  1. 两套 API 的功能对照表
  2. 同一件事的两种写法（拼接、取后缀、判断存在）
  3. os.path 返回字符串，pathlib 返回对象（链式调用）
  4. 各自的优势场景：旧库兼容 / 命令行处理用 os.path；新代码用 pathlib
  5. 混用时的坑：pathlib 接受 str，os.path 接受 Path（因为 Path 支持 __fspath__）
  6. os.walk vs Path.rglob 的实际差异
"""

import os
import os.path as osp
from pathlib import Path
import tempfile


# ----------------------------------------------------------- 功能对照
def demo_table():
    rows = [
        ('拼接',          'os.path.join(a, b)',           'Path(a) / b'),
        ('取目录名',       'os.path.dirname(p)',           'Path(p).parent'),
        ('取文件名',       'os.path.basename(p)',          'Path(p).name'),
        ('拆后缀',         'os.path.splitext(p)',          'Path(p).suffix / .stem'),
        ('换后缀',         '(手工拼接)',                    'Path(p).with_suffix()'),
        ('绝对路径',       'os.path.abspath(p)',           'Path(p).resolve()'),
        ('规范化',         'os.path.normpath(p)',          'Path(p).resolve(strict=False)'),
        ('是否存在',       'os.path.exists(p)',            'Path(p).exists()'),
        ('是文件',         'os.path.isfile(p)',            'Path(p).is_file()'),
        ('是目录',         'os.path.isdir(p)',             'Path(p).is_dir()'),
        ('文件大小',       'os.path.getsize(p)',           'Path(p).stat().st_size'),
        ('修改时间',       'os.path.getmtime(p)',          'Path(p).stat().st_mtime'),
        ('列目录',         'os.listdir(d)',                '[p for p in Path(d).iterdir()]'),
        ('递归遍历',       'os.walk(d)',                   'Path(d).rglob("*")'),
        ('模式匹配',       'glob.glob(pat)',              'Path(d).glob(pat)'),
        ('创建目录',       'os.makedirs(d, exist_ok=True)', 'Path(d).mkdir(parents=True, exist_ok=True)'),
        ('删除目录',       'os.rmdir(d)',                  'Path(d).rmdir()'),
        ('删除文件',       'os.remove(p)',                 'Path(p).unlink()'),
        ('读文本',         'open(p).read()',               'Path(p).read_text()'),
        ('写文本',         'open(p, "w").write(s)',        'Path(p).write_text(s)'),
        ('相对路径',       'os.path.relpath(p, start)',    'p.relative_to(start)'),
        ('同盘分隔符',     'os.sep',                       '(Path 自动处理)'),
    ]
    print(f'  {"操作":<10} {"os.path":<34} pathlib')
    print('  ' + '-' * 78)
    for op, a, b in rows:
        print(f'  {op:<10} {a:<34} {b}')


def demo_same_task():
    """同一个任务，两种写法。"""
    p = '/data/reports/2026/q4/summary.csv'

    print('  目标路径', p)
    print('  os.path 写法：')
    print('    dirname  ', osp.dirname(p))
    print('    basename ', osp.basename(p))
    stem, ext = osp.splitext(osp.basename(p))
    print('    splitext ', (stem, ext))
    new = osp.join(osp.dirname(p), stem + '.xlsx')
    print('    换后缀   ', new)
    print('    ↑ 注意这个结果在 Windows 上混了正斜杠和反斜杠：')
    print('      dirname 保留了原来的 /，join 又加了 \\，于是成了混合分隔符')
    print('      幸好 Windows 两种都认，但这种字符串一旦输出到别处就会出问题')

    print('  pathlib 写法：')
    pp = Path(p)
    print('    parent   ', pp.parent)
    print('    name     ', pp.name)
    print('    suffix   ', pp.suffix, ' stem', pp.stem)
    print('    换后缀   ', pp.with_suffix('.xlsx'))
    print('  链式调用（os.path 做不到）：')
    print('    两级的上级名 ', pp.parent.parent.name)
    print('    只要 .csv 的下一级', pp.parent / pp.stem.upper())


def demo_types():
    """返回值类型不同带来写法差异。"""
    p = os.path.join('data', 'a.txt')
    pp = Path('data') / 'a.txt'
    print('  os.path.join 返回', type(p).__name__, ':', p)
    print('  Path / 返回      ', type(pp).__name__, ':', pp)
    print('  Path 是 str 吗？', isinstance(pp, str), '（不是，但支持 __fspath__）')

    # 互操作：os.path 能接受 Path，因为 os.fspath() 协议
    print('  os.path.basename(Path(...))', osp.basename(pp), '✓ 可用')
    print('  os.fspath(Path(...))        ', os.fspath(pp))
    print('  反过来 Path(str) 也接受        ', Path(p))
    print('  需要真正的 str 时用 str(p) 或 p.as_posix()  ', str(pp), pp.as_posix())


def demo_walk_vs_rglob():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        for rel in ['a.py', 'b.txt', 'sub/c.py', 'sub/deep/d.py', 'sub/empty.txt']:
            f = root / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(rel, encoding='utf-8')

        print('  os.walk 输出（目录, 子目录列表, 文件列表）：')
        for dirpath, dirnames, filenames in os.walk(root):
            rel = os.path.relpath(dirpath, root).replace(os.sep, '/')
            print(f'    dir={rel:<10} dirs={sorted(dirnames)} files={sorted(filenames)}')

        print('  Path.rglob("*") 输出（平铺全部条目，需要自己区分）：')
        for p in sorted(root.rglob('*')):
            kind = 'DIR ' if p.is_dir() else 'FILE'
            print(f'    {kind} {p.relative_to(root).as_posix()}')

        print('  差异总结：')
        print('    os.walk  自顶向下/自底向上，天然按目录分组，可原地裁剪 dirnames')
        print('    rglob    平铺迭代，写过滤逻辑更直观')
        print('    只想要文件 → rglob 后过滤 is_file()')
        print('              或 os.walk 里直接用 filenames')

        # os.walk 的经典用法：原地改 dirnames 来剪枝
        print('  os.walk 剪枝（跳过 sub 目录）：')
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d != 'sub']
            print('   ', os.path.relpath(dirpath, root), filenames)


def demo_pathlib_advantage():
    """pathlib 更适合的场景。"""
    print('  1) 链式推导，读到就懂：')
    p = Path('/proj/src/utils/helpers.py')
    print('     ', p.parent.name, '/', p.stem, '→',
          f'{p.parent.name}.{p.stem}')

    print('  2) 路径集合运算（去重、排序、切片）：')
    files = [Path('/a/b.py'), Path('/a/c.txt'), Path('/a/d.py')]
    print('     按后缀分组', {s: len([f for f in files if f.suffix == s])
                          for s in {f.suffix for f in files}})
    paths = [Path('b'), Path('a'), Path('c')]
    print('     排序      ', [str(x) for x in sorted(paths)])
    print('     Path 可放进 set/dict：', len({Path('a'), Path('a'), Path('b')}))

    print('  3) 判断与操作一个对象完成：')
    with tempfile.TemporaryDirectory() as td:
        d = Path(td) / 'x'
        print('     建目录前 exists:', d.exists())
        d.mkdir(parents=True)
        (d / 'f.txt').write_text('hi', encoding='utf-8')
        print('     建完后 exists:', d.exists(),
              ' 子文件:', [p.name for p in d.iterdir()])
        (d / 'f.txt').unlink()
        d.rmdir()
        print('     清理后 exists:', d.exists())


def demo_ospath_advantage():
    """os.path 仍然更合适的地方。"""
    print('  1) 刻意保留原始写法：')
    p = 'a//b/./c/../d'
    print('     normpath', osp.normpath(p), '（纯字符串归一化，不碰磁盘）')
    print('     Path(...) =', Path(p), '（保留原样，不做 .. 折叠）')
    print('     Path 对应的 PurePosixPath 归一化也要 resolve(strict=False)，')
    print('     而 os.path.normpath 永远不访问磁盘，更适合做纯文本处理')

    print('  2) 需要字符串返回值直接参与格式化/正则：')
    s = osp.join('a', 'b', 'c.txt')
    print('     "路径是 " + ' + s if isinstance(s, str) else '')

    print('  3) 处理命令行传来的原始参数（不产生对象开销）：')
    import sys
    print('     sys.argv 是 str 列表，用 osp 处理零转换成本')

    print('  4) 老库/老代码的兼容成本：')
    print('     很多第三方库的返回值就是 str，混用时要 str() 转换')
    print('     新项目建议统一用 pathlib，边界处用 str() 转换一次即可')


def demo_migration():
    """迁移清单：哪些习惯要改。"""
    items = [
        ('os.path.join', 'Path / Path（注意 / 两侧至少一个是 Path 对象）'),
        ('os.path.exists', 'Path.exists()（注意有时想用 is_file/is_dir 更精确）'),
        ('if os.path.isdir(p): os.makedirs(p)', 'Path(p).mkdir(parents=True, exist_ok=True)'),
        ('os.remove', 'Path.unlink()'),
        ('os.rmdir', 'Path.rmdir()（只删空目录，递归删除仍用 shutil.rmtree）'),
        ('os.rename', 'Path.rename()（跨盘移动仍需 shutil.move）'),
        ('os.listdir', 'Path.iterdir()（返回 Path，省一次拼接）'),
        ('open(p)', 'Path.read_text() / 更好的做法是 Path.open()'),
        ('os.path.getsize', 'Path.stat().st_size'),
        ('os.getcwd()', 'Path.cwd()'),
    ]
    print('  常见迁移对照：')
    for old, new in items:
        print(f'    {old:<42} → {new}')

    print('  特别提醒：')
    print('    · Path.rename() 不能跨文件系统，跨盘用 shutil.move')
    print('    · Path.rmdir() 只删空目录，递归删除用 shutil.rmtree')
    print('    · Path.write_text 默认用 locale 编码，务必显式 encoding="utf-8"')
    print('    · Path.resolve() 在 3.6+ 默认 strict=False，但会访问磁盘')
    print('    · 路径比较 Path == Path 不比文件实体，要 samefile 或 resolve')


def demo_compat():
    """混用的安全写法。"""
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / 'x.txt'
        p.write_text('data', encoding='utf-8')

        # 传给 os.path 系列函数：直接传 Path 即可
        print('  直接传 Path 给 os.path：')
        print('    exists  ', osp.exists(p))
        print('    getsize ', osp.getsize(p))
        print('    isfile  ', osp.isfile(p))

        # 传给需要 str 的地方（如 subprocess 参数、正则）
        import subprocess
        print('  subprocess 可以直接传 Path（3.6+）：')
        print('    ', subprocess.run(['cmd', '/c', 'echo', str(p)],
                                     capture_output=True, text=True,
                                     errors='replace').returncode,
              '（返回码 0 表示成功）' if os.name == 'nt' else '')

        # 拼接时 str + Path 会报错
        try:
            'prefix_' + p
        except TypeError as e:
            print('  str + Path 报错：', e)
        print('  正确做法：f"prefix_{p}" 或 "prefix_" + str(p)')


def main():
    print('=== 1. 功能对照表 ===')
    demo_table()
    print('=== 2. 同一个任务的两种写法 ===')
    demo_same_task()
    print('=== 3. 返回值类型差异 ===')
    demo_types()
    print('=== 4. os.walk vs rglob ===')
    demo_walk_vs_rglob()
    print('=== 5. pathlib 更合适的场景 ===')
    demo_pathlib_advantage()
    print('=== 6. os.path 仍更合适的地方 ===')
    demo_ospath_advantage()
    print('=== 7. 迁移清单 ===')
    demo_migration()
    print('=== 8. 混用的安全写法 ===')
    demo_compat()


if __name__ == '__main__':
    main()
