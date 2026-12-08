# -*- coding: utf-8 -*-
"""195. shutil 文件操作

知识点：
  1. copy / copy2 / copyfile / copytree 的区别（元数据是否保留）
  2. move 与 rename 的差别：move 可跨文件系统
  3. rmtree 递归删除（危险操作，务必确认路径）
  4. disk_usage 查看磁盘空间
  5. make_archive / unpack_archive 打包解包
  6. which 查找可执行文件
"""

import shutil
import os
import tempfile
from pathlib import Path
import time


def demo_copy():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        src = root / 'src.txt'
        src.write_text('hello shutil', encoding='utf-8')
        os.utime(src, (1000000000, 1000000000))     # 设一个明显的旧时间戳

        print('  源文件       ', src.name,
              ' mtime=', int(src.stat().st_mtime), ' size=', src.stat().st_size)

        # copyfile：只复制内容，不复制权限和时间
        a = root / 'a_copyfile.txt'
        shutil.copyfile(src, a)
        print('  copyfile     mtime=', int(a.stat().st_mtime),
              '（变成当前时间了）')

        # copy：复制内容和权限，不复制时间
        b = root / 'b_copy.txt'
        shutil.copy(src, b)
        print('  copy         mtime=', int(b.stat().st_mtime),
              ' mode=', oct(b.stat().st_mode)[-3:])

        # copy2：内容和全部元数据（时间也保留）
        c = root / 'c_copy2.txt'
        shutil.copy2(src, c)
        print('  copy2        mtime=', int(c.stat().st_mtime),
              '← 保留了原时间戳')

        # copyfileobj：处理文件对象（可加进度回调）
        d = root / 'd_stream.txt'
        with src.open('rb') as fin, d.open('wb') as fout:
            shutil.copyfileobj(fin, fout, length=1024)
        print('  copyfileobj  content=', d.read_text(encoding='utf-8'))

        # samefile 判断是否同一文件
        print('  samefile(src, a)', os.path.samefile(src, a))
        try:
            shutil.copy(src, src)
        except shutil.SameFileError:
            print('  copy 到自己会抛 SameFileError ✓')

        print('  选择建议：')
        print('    备份/迁移 → copy2（保留时间）')
        print('    临时中间文件 → copyfile（最快）')
        print('    需要保留权限位 → copy')


def demo_copytree():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        src = root / 'project'
        for rel in ['README.md', 'src/main.py', 'src/lib/util.py',
                    'tests/test_a.py', 'build/output.bin']:
            f = src / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(f'content of {rel}', encoding='utf-8')

        def show(p):
            for x in sorted(p.rglob('*')):
                kind = 'D' if x.is_dir() else 'F'
                print(f'      {kind} {x.relative_to(p).as_posix()}')

        print('  源目录：')
        show(src)

        dst = root / 'backup'
        shutil.copytree(src, dst)
        print('  copytree 之后（无过滤）：')
        show(dst)

        # ignore 参数：跳过目录/文件
        dst2 = root / 'backup_nobuild'
        ignore = shutil.ignore_patterns('build', '*.bin', '__pycache__')
        shutil.copytree(src, dst2, ignore=ignore)
        print('  ignore_patterns("build", "*.bin") 之后：')
        show(dst2)

        # 自定义 ignore 函数：只保留目录和 .py 文件
        def only_py(dir_path, names):
            return [n for n in names
                    if not (n.endswith('.py') or
                            (Path(dir_path) / n).is_dir())]

        dst3 = root / 'backup_onlypy'
        shutil.copytree(src, dst3, ignore=only_py)
        print('  只留 .py 文件（目录结构会保留，哪怕里面空了）：')
        show(dst3)
        print('    ↑ build 目录还在，只是里面没有文件 —— ignore 只过滤条目，')
        print('      不会因为目录变空就跳过它')

        # dirs_exist_ok：目标已存在时不报错
        try:
            shutil.copytree(src, dst)
        except FileExistsError:
            print('  目标已存在会抛 FileExistsError ✓')
        shutil.copytree(src, dst, dirs_exist_ok=True)
        print('  加 dirs_exist_ok=True 后可合并复制 ✓')


def demo_move():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        f = root / 'a.txt'
        f.write_text('x', encoding='utf-8')

        # rename：同目录改名
        f.rename(root / 'b.txt')
        print('  rename 后', [p.name for p in root.iterdir()])

        # move：可跨目录，也可跨盘
        sub = root / 'sub'
        sub.mkdir()
        shutil.move(str(root / 'b.txt'), str(sub / 'c.txt'))
        print('  move 之后', [p.name for p in root.iterdir()],
              ' sub 内:', [p.name for p in sub.iterdir()])

        # move 目录
        sub2 = root / 'sub2'
        shutil.move(str(sub), str(sub2))
        print('  移动目录后', [p.name for p in root.iterdir()])

        # 覆盖行为：move 到已存在的目标
        x = root / 'x.txt'
        x.write_text('new', encoding='utf-8')
        y = root / 'y.txt'
        y.write_text('old', encoding='utf-8')
        shutil.move(str(x), str(y))
        print('  move 覆盖同名文件后 y 的内容 =',
              repr(y.read_text(encoding='utf-8')), '（被覆盖，x 消失）')
        print('  注意：shutil.move 在同盘时等价于 os.rename，跨盘时是复制后删除')
        print('        跨盘复制不会保留所有元数据，需要保留就用 copy2 + unlink')


def demo_rmtree():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        target = root / 'trash'
        for i in range(3):
            (target / f'd{i}').mkdir(parents=True)
            (target / f'd{i}' / 'f.txt').write_text('x', encoding='utf-8')

        print('  删除前条目数', len(list(target.rglob('*'))))
        shutil.rmtree(target)
        print('  删除后存在？', target.exists())

        print('  安全要点：')
        print('    1. rmtree 不可恢复，先确认路径')
        print('    2. 拒绝空串/根目录/家目录这类危险路径')
        print('    3. 想“移到回收站”用 send2trash 第三方库')

        # 实现一个带护栏的删除函数
        def safe_rmtree(p, allowed_root):
            p = Path(p).resolve()
            allowed = Path(allowed_root).resolve()
            if not p.exists():
                return f'不存在：{p}'
            if p == allowed:
                return f'拒绝删除根目录本身：{p}'
            if allowed not in p.parents:
                return f'拒绝：{p} 不在 {allowed} 之内'
            if len(p.parts) < 3:
                return f'拒绝：路径层级过浅 {p}'
            shutil.rmtree(p)
            return f'已删除 {p}'

        print('  带护栏的 safe_rmtree：')
        t1 = root / 't1'
        t1.mkdir()
        print('    ', safe_rmtree(t1, root))
        print('    ', safe_rmtree(root, root))
        print('    ', safe_rmtree(Path('/tmp'), root))
        print('    ', safe_rmtree(root / 'notexist', root))

        # onerror 处理只读文件（Windows 常见）
        print('  Windows 上删除只读文件会失败，需要 onerror 回调先改权限：')
        print('    shutil.rmtree(p, onexc=handler)  # 3.12+ 用 onexc 替代 onerror')


def demo_disk():
    total, used, free = shutil.disk_usage('.')
    gb = 1024 ** 3
    print(f'  当前目录所在磁盘：')
    print(f'    总容量 {total / gb:>8.2f} GB')
    print(f'    已使用 {used / gb:>8.2f} GB  ({used / total * 100:.1f}%)')
    print(f'    可用   {free / gb:>8.2f} GB')
    bar_len = 40
    filled = int(used / total * bar_len)
    print('    [' + '#' * filled + '.' * (bar_len - filled) + ']')

    # 检查剩余空间是否够复制
    need = 10 * 1024 ** 3
    print(f'  能否容纳 10 GB 的复制任务：{free >= need}')
    print('  → 复制大文件前先 disk_usage 检查，避免中途失败留下半个文件')


def demo_archive():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        src = root / 'data'
        for i in range(3):
            (src / 'sub').mkdir(parents=True, exist_ok=True)
            (src / f'f{i}.txt').write_text(f'file {i}', encoding='utf-8')
        (src / 'sub' / 'deep.txt').write_text('deep', encoding='utf-8')

        # make_archive 支持 zip / tar / gztar / bztar / xztar
        for fmt in ['zip', 'gztar', 'tar']:
            out = shutil.make_archive(str(root / f'pack_{fmt}'),
                                      fmt, root_dir=src)
            p = Path(out)
            print(f'  make_archive({fmt:<6}) → {p.name:<16} '
                  f'{p.stat().st_size:>6} 字节')

        # unpack_archive 自动识别格式
        unpack_to = root / 'unpacked'
        shutil.unpack_archive(str(root / 'pack_zip.zip'), str(unpack_to))
        print('  unpack_archive 解出：')
        for x in sorted(unpack_to.rglob('*')):
            kind = 'D' if x.is_dir() else 'F'
            print(f'    {kind} {x.relative_to(unpack_to).as_posix()}')

        # 更细粒度控制用 zipfile（能设压缩级别、过滤文件）
        import zipfile
        zpath = root / 'custom.zip'
        with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for f in src.rglob('*.txt'):
                # 第二参数是压缩包内的路径
                z.write(f, f.relative_to(src).as_posix())
        with zipfile.ZipFile(zpath) as z:
            print('  自定义 zip 条目：', z.namelist())
            print('  压缩后大小', zpath.stat().st_size, '字节')

        print('  安全提醒：解压外部 zip 前要防 Zip Slip（../ 逃逸），')
        print('            详见 174.py 的 safe_extract 实现')


def demo_which():
    for name in ['python', 'git', 'notexist_xyz', 'cmd', 'bash']:
        p = shutil.which(name)
        print(f'  which({name:<12}) → {p}')
    print('  which 用于检查命令行工具是否可用，返回 None 表示没找到')

    # 一定要用绝对路径调用外部程序（避免 PATH 劫持）
    py = shutil.which('python') or shutil.which('python3')
    print('  Python 解释器绝对路径：', py)
    print('  跨平台查找多个候选：')
    for cand in ['python3', 'python', 'py']:
        found = shutil.which(cand)
        if found:
            print(f'    第一个可用的 {cand} → {found}')
            break


def demo_summary():
    """综合：用 shutil 实现一个简单的目录同步。"""
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        src = root / 'src'
        dst = root / 'dst'
        (src / 'keep').mkdir(parents=True)
        (src / 'keep' / 'a.txt').write_text('aaa', encoding='utf-8')
        (src / 'b.txt').write_text('bbb', encoding='utf-8')
        (dst / 'keep').mkdir(parents=True)
        (dst / 'old.txt').write_text('old', encoding='utf-8')

        def sync(s, d):
            s, d = Path(s), Path(d)
            copied, skipped = 0, 0
            for f in s.rglob('*'):
                if not f.is_file():
                    continue
                rel = f.relative_to(s)
                target = d / rel
                if target.exists():
                    # 时间更新则覆盖
                    if f.stat().st_mtime > target.stat().st_mtime:
                        shutil.copy2(f, target)
                        copied += 1
                    else:
                        skipped += 1
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, target)
                    copied += 1
            return copied, skipped

        c, s = sync(src, dst)
        print(f'  同步完成：复制 {c} 个，跳过 {s} 个')
        print('  dst 内容：', sorted(p.relative_to(dst).as_posix()
                                 for p in dst.rglob('*') if p.is_file()))

        # 修改源文件后再同步
        import time as _t
        _t.sleep(0.01)
        (src / 'b.txt').write_text('bbb-updated', encoding='utf-8')
        c, s = sync(src, dst)
        print(f'  再次同步：复制 {c} 个，跳过 {s} 个')
        print('  dst/b.txt 内容 =', (dst / 'b.txt').read_text(encoding='utf-8'))


def main():
    print('=== 1. copy / copy2 / copyfile 的区别 ===')
    demo_copy()
    print('=== 2. copytree 与过滤 ===')
    demo_copytree()
    print('=== 3. rename 与 move ===')
    demo_move()
    print('=== 4. rmtree 与安全护栏 ===')
    demo_rmtree()
    print('=== 5. disk_usage 磁盘空间 ===')
    demo_disk()
    print('=== 6. 打包与解包 ===')
    demo_archive()
    print('=== 7. which 查找可执行文件 ===')
    demo_which()
    print('=== 8. 综合：目录同步 ===')
    demo_summary()


if __name__ == '__main__':
    main()
