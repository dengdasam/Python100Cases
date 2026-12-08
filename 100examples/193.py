# -*- coding: utf-8 -*-
"""193. pathlib 路径操作

知识点：
  1. Path 对象用 / 拼接路径，跨平台自动处理分隔符
  2. 后缀栈：suffix / suffixes / stem / with_suffix
  3. 遍历：iterdir / glob / rglob，返回生成器不是列表
  4. 读写：read_text / write_text（注意 encoding）与 read_bytes
  5. 判断：exists / is_file / is_dir / is_symlink
  6. PurePath 家族：不碰文件系统，只做字符串运算（可测试）
"""

from pathlib import Path, PurePosixPath, PureWindowsPath, PurePath
import tempfile
import os


# ------------------------------------------------------------ 拼接与拆分
def demo_join():
    # 注意：示例里用 PurePosixPath 演示，避免在 Windows 上被解释成盘符路径
    p = PurePosixPath('/home/user') / 'docs' / 'report.pdf'
    print('  用 / 拼接        ', p, '（PurePosixPath，跨平台一致）')
    print('  同样写法用 Path   ', Path('/home/user') / 'docs' / 'report.pdf',
          '← 在 Windows 上会变成本地风格')

    # parts 拆解
    print('  parts            ', p.parts)
    print('  parent           ', p.parent)
    print('  parent.parent    ', p.parent.parent)
    print('  name             ', p.name)
    print('  stem（去后缀）    ', p.stem)
    print('  suffix（后缀）    ', p.suffix)
    print('  suffixes（全部）  ', PurePosixPath('archive.tar.gz').suffixes)
    print('  anchor（根）      ', p.anchor)

    # 修改
    print('  with_suffix(".txt")', p.with_suffix('.txt'))
    print('  with_name("x.csv") ', p.with_name('x.csv'))

    # 多重后缀的处理
    f = PurePosixPath('report.tar.gz')
    print('  report.tar.gz 的 stem =', f.stem, ' suffix =', f.suffix,
          ' → 只剥掉最后一层')
    print('  想剥掉 .tar.gz 要手工处理:', f.name.replace('.tar.gz', ''))


def demo_cross_platform():
    """PurePath：纯字符串运算，不触碰文件系统，最适合单元测试。"""
    win = PureWindowsPath(r'C:\Users\me\data\a.txt')
    pos = PurePosixPath('/home/me/data/a.txt')
    print('  Windows 路径', win)
    print('    drive', win.drive, ' root', win.root, ' parts', win.parts)
    print('  Posix 路径  ', pos)
    print('    drive', repr(pos.drive), ' root', pos.root)

    # 在一个平台上也能“假装”处理另一个平台的路径
    print('  在 Windows 上算 Posix 路径：')
    print('    PurePosixPath("/a") / "b" / "c" =', PurePosixPath('/a') / 'b' / 'c')
    print('  在 Posix 上算 Windows 路径：')
    print('    PureWindowsPath("C:/a") / "b" =', PureWindowsPath('C:/a') / 'b')

    # 分隔符差异
    print('  同一个文件在不同平台的表示：')
    print('    Windows:', PureWindowsPath('a/b/c.txt'))
    print('    Posix  :', PurePosixPath('a/b/c.txt'))
    print('  注意：Path 在 Windows 上会自动把 / 转成 \\ 显示，但代码里写 / 就行')


def demo_workdir():
    """项目内文件定位：__file__ vs cwd，这是最容易搞错的地方。"""
    print('  当前工作目录 cwd()      ', Path.cwd())
    print('  本脚本所在目录            ', Path(__file__).resolve().parent)
    print('  本脚本文件名              ', Path(__file__).name)
    print('  本脚本绝对路径            ', Path(__file__).resolve())

    # 用于定位“与脚本同级的资源文件”
    here = Path(__file__).resolve().parent
    data_dir = here / 'data'
    print('  推荐的资源目录写法        ', data_dir)
    print('  → 用 __file__ 定位，不受启动目录影响；')
    print('    用 cwd 定位则依赖于“从哪里运行脚本”，很容易出错')

    # relative_to / is_relative_to
    try:
        rel = Path(__file__).resolve().relative_to(here)
        print('  relative_to(脚本目录)     ', rel)
    except ValueError as e:
        print('  relative_to 失败：', e)

    if hasattr(Path, 'is_relative_to'):
        print('  is_relative_to            ',
              Path(__file__).resolve().is_relative_to(here))


def demo_glob():
    """glob / rglob：模式匹配（注意返回生成器）。"""
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        # 造一棵小目录树
        tree = {
            'a.py': 'print(1)',
            'b.txt': 'hello',
            'pkg/c.py': 'print(2)',
            'pkg/d.md': '# doc',
            'pkg/sub/e.py': 'print(3)',
            'pkg/sub/f.txt': 'world',
        }
        for rel, content in tree.items():
            p = root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding='utf-8')

        print('  目录结构：')
        for rel in sorted(tree):
            print('   ', rel)

        print('  root.iterdir()（只一层）：')
        for p in sorted(root.iterdir()):
            print('   ', p.name, '/ (目录)' if p.is_dir() else '')

        print('  glob("*.py")（只当前层）：')
        print('   ', sorted(p.name for p in root.glob('*.py')))

        print('  rglob("*.py")（递归）：')
        print('   ', sorted(p.relative_to(root).as_posix()
                         for p in root.rglob('*.py')))

        print('  rglob("*") 全部条目：')
        print('   ', sorted(p.relative_to(root).as_posix()
                         for p in root.rglob('*')))

        # 通配符
        print('  glob("[ab].*")：', sorted(p.name for p in root.glob('[ab].*')))
        print('  rglob("**/sub/*")：',
              sorted(p.name for p in root.rglob('sub/*')))

        # 注意：glob 返回生成器，重复迭代会空
        gen = root.glob('*.py')
        print('  第一次 list:', len(list(gen)))
        print('  第二次 list:', len(list(gen)), '← 生成器已耗尽')

        # 按 glob 模式过滤目录
        print('  所有目录：', sorted(p.relative_to(root).as_posix()
                                 for p in root.rglob('*') if p.is_dir()))

        # 统计
        total = sum(1 for _ in root.rglob('*') if _.is_file())
        size = sum(p.stat().st_size for p in root.rglob('*') if p.is_file())
        print(f'  文件总数 {total}，总字节 {size}')


def demo_read_write():
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / 'demo.txt'
        # 必须显式指定 encoding！Windows 默认是 GBK
        f.write_text('第一行\n第二行\n', encoding='utf-8')
        print('  写入完成，大小', f.stat().st_size, '字节')
        print('  读回（utf-8）:')
        for i, line in enumerate(f.read_text(encoding='utf-8').splitlines(), 1):
            print(f'    {i}: {line}')

        # 追加
        with f.open('a', encoding='utf-8') as fh:
            fh.write('第三行\n')
        print('  追加后行数', len(f.read_text(encoding='utf-8').splitlines()))

        # 逐行读（大文件必须这样）
        print('  逐行迭代：')
        with f.open('r', encoding='utf-8') as fh:
            for i, line in enumerate(fh, 1):
                print(f'    {i}: {line.rstrip()}')

        # 二进制
        b = Path(td) / 'data.bin'
        b.write_bytes(b'\x00\x01\x02\xff')
        print('  二进制读回', b.read_bytes())
        print('  stat 信息   size=', b.stat().st_size,
              ' mtime=', int(b.stat().st_mtime))

        # 一次性读写小文件的便捷方法 vs 大文件
        print('  小文件用 read_text/write_text，大文件用 open 流式处理')


def demo_dirs():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        deep = root / 'a' / 'b' / 'c'
        # parents=True：中间目录不存在就建；exist_ok=True：已存在不报错
        deep.mkdir(parents=True, exist_ok=True)
        print('  创建多层目录', deep.relative_to(root).as_posix(),
              ' 存在:', deep.is_dir())

        # 再建一次不报错
        deep.mkdir(parents=True, exist_ok=True)
        print('  重复 mkdir(exist_ok=True) 不报错 ✓')

        try:
            deep.mkdir()
        except FileExistsError as e:
            print('  不加 exist_ok 会报错：', type(e).__name__)

        # 列出存在的父级
        print('  每一级都存在：')
        for p in [root, root / 'a', root / 'a' / 'b', deep]:
            print(f'    {p.relative_to(root).as_posix() or ".":<8} exists={p.exists()}')

        # 安全删除：只删空目录
        empty = root / 'empty'
        empty.mkdir()
        empty.rmdir()
        print('  删除空目录 ✓', empty.exists())
        try:
            (root / 'a').rmdir()
        except OSError as e:
            print('  删除非空目录会报错：', type(e).__name__, '（要递归删除用 shutil.rmtree）')


def demo_compare_ops():
    """Path 的比较与排序。"""
    paths = [Path('b.txt'), Path('a.txt'), Path('C.txt'), Path('a1.txt')]
    print('  原始', [str(p) for p in paths])
    print('  排序（按字符串）', [str(p) for p in sorted(paths)])
    print('  按名字排序       ', [str(p) for p in sorted(paths, key=lambda x: x.name)])
    print('  按后缀分组       ',
          {s: [str(p) for p in paths if p.suffix == s]
           for s in sorted({p.suffix for p in paths})})

    # == 比较的是路径字符串（规范化后），不是文件实体
    a = Path('/tmp/x/../x/a.txt')
    b = Path('/tmp/x/a.txt')
    print('  a =', a)
    print('  b =', b)
    print('  a == b ?', a == b, '← False，Path 不做 .. 归一化，只比字面量')
    print('  a.resolve() =', a.resolve(), '（会触及文件系统，且两者都不存在时')
    print('                              Windows 上可能抛错，因此要小心）')
    print('  → 要判断两个路径是否指向同一文件，用 os.path.samefile()')
    print('    （要求文件已存在），或者两边都先 resolve(strict=False)')

    # as_posix 统一成 /，便于输出到 JSON/CSV
    print('  as_posix()', [p.as_posix() for p in paths])


def demo_uri():
    """Path 与 file:// URI 互转（3.13+ 有 from_uri/as_uri）。"""
    # as_uri() 只接受绝对路径，所以先在临时目录里造一个真实路径
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / 'a b' / 'c.txt'
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text('x', encoding='utf-8')
        uri = p.as_uri()
        print('  路径', p)
        print('  as_uri()', uri)
        print('  注意空格被编码成 %20，中文也会被百分号编码')

        if hasattr(Path, 'from_uri'):
            print('  from_uri()', Path.from_uri(uri), '（3.13+）')
        else:
            print('  3.13 之前要手工解析：')
            from urllib.request import url2pathname
            from urllib.parse import urlparse, unquote
            u = urlparse(uri)
            print('    netloc=', u.netloc, ' path=', unquote(u.path))
            print('    url2pathname →', url2pathname(unquote(u.path)))

        # 相对路径不能转 URI
        try:
            Path('relative.txt').as_uri()
        except ValueError as e:
            print('  相对路径 as_uri() 报错：', e)


def main():
    print('=== 1. 拼接与拆分 ===')
    demo_join()
    print('=== 2. 跨平台路径 ===')
    demo_cross_platform()
    print('=== 3. cwd 与 __file__ ===')
    demo_workdir()
    print('=== 4. glob 与 rglob ===')
    demo_glob()
    print('=== 5. 读写文本与二进制 ===')
    demo_read_write()
    print('=== 6. 目录创建与删除 ===')
    demo_dirs()
    print('=== 7. 路径比较与排序 ===')
    demo_compare_ops()
    print('=== 8. 路径与 URI 互转 ===')
    demo_uri()


if __name__ == '__main__':
    main()
