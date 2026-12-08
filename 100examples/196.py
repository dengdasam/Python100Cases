# -*- coding: utf-8 -*-
"""196. tempfile 临时文件

知识点：
  1. TemporaryDirectory：with 结束时自动递归删除
  2. NamedTemporaryFile：有名字、可被其他程序打开
  3. TemporaryFile：匿名文件（Linux 上无文件系统条目）
  4. mkstemp / mkdtemp：返回裸文件描述符或路径
  5. 为什么不要用固定名字的临时文件（并发冲突、符号链接攻击）
  6. delete=False 的陷阱与手工清理
"""

import tempfile
import os
from pathlib import Path
import shutil


# ----------------------------------------------------------- 临时目录
def demo_temporary_directory():
    print('  默认临时目录  ', tempfile.gettempdir())

    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        print('  with 内路径    ', td)
        print('  这个目录存在？  ', p.exists())
        (p / 'a.txt').write_text('hi', encoding='utf-8')
        (p / 'sub').mkdir()
        print('  写入文件后条目  ', sorted(x.name for x in p.iterdir()))
        kept = td

    print('  with 退出后存在？', Path(kept).exists(), '← 自动递归删除了')

    # 自定义前缀后缀，方便定位
    with tempfile.TemporaryDirectory(prefix='myapp_', suffix='_tmp') as td2:
        print('  带前缀后缀     ', Path(td2).name)

    # 指定 dir 参数放在项目内（跨盘复制会慢，但便于调试观察）
    with tempfile.TemporaryDirectory() as base:
        with tempfile.TemporaryDirectory(dir=base) as inner:
            print('  嵌套在指定目录内', Path(inner).relative_to(base).as_posix()
                  or '（就是 base 本身）')


# --------------------------------------------------------- 具名临时文件
def demo_named_file():
    """NamedTemporaryFile：有真实路径，可被外部程序读取。"""
    with tempfile.NamedTemporaryFile(mode='w+', suffix='.txt',
                                     prefix='report_', delete=True,
                                     encoding='utf-8') as f:
        print('  name =', Path(f.name).name)
        f.write('第一行\n第二行\n')
        f.flush()                     # 必须 flush 才能被其他读者看到
        print('  路径存在？', Path(f.name).exists())
        # 自己这个句柄可以正常读
        f.seek(0)
        print('  用自己的句柄读回', repr(f.read()))
        saved = f.name

        # 关键平台差异：Windows 上 delete=True 时文件被独占锁定
        try:
            Path(f.name).read_text(encoding='utf-8')
            print('  另一个句柄能读  True（POSIX 行为）')
        except PermissionError:
            print('  另一个句柄能读  False（Windows 行为：独占锁定）')

    print('  关闭后存在？', Path(saved).exists(), '← delete=True 自动删了')

    # delete=False：关闭后文件保留，需要自己删
    tmp = tempfile.NamedTemporaryFile(mode='w', suffix='.log',
                                      delete=False, encoding='utf-8')
    tmp.write('keep me')
    tmp.close()
    print('  delete=False 关闭后存在？', Path(tmp.name).exists())
    print('  内容', repr(Path(tmp.name).read_text(encoding='utf-8')))

    # 可读回方式打开
    with open(tmp.name, 'r', encoding='utf-8') as fh:
        print('  通过第二个句柄读回', repr(fh.read()))

    os.unlink(tmp.name)
    print('  手工 unlink 后存在？', Path(tmp.name).exists())

    print('  Windows 注意：delete=True 时其他程序打不开这个文件（独占句柄）')
    print('               需要共享访问就用 delete=False，用完自己删')


def demo_anonymous_file():
    """TemporaryFile：没有名字（Linux 上是 unlinked inode）。"""
    with tempfile.TemporaryFile(mode='w+', encoding='utf-8') as f:
        f.write('匿名内容')
        f.seek(0)
        print('  TemporaryFile 读回', repr(f.read()))
        print('  name 属性', getattr(f, 'name', '（无）'))
    print('  关闭即消失，连路径都不存在，最干净的临时存储')

    # SpooledTemporaryFile：先存内存，超阈值落盘
    with tempfile.SpooledTemporaryFile(max_size=100, mode='w+',
                                       encoding='utf-8') as f:
        f.write('x' * 10)
        print('  Spooled 10 字节 是否已落盘？',
              not isinstance(f._file, type(open(os.devnull))))
        f.write('y' * 200)
        f.seek(0)
        print('  Spooled 写入 210 字节后读回长度', len(f.read()))
    print('  SpooledTemporaryFile：小数据在内存里，超过 max_size 才落盘，')
    print('                        适合“通常很小、偶尔变大”的中间结果')


# -------------------------------------------------------- mkstemp/mkdtemp
def demo_mkstemp():
    """mkstemp 返回 (fd, path)，需要自己关 fd 和删文件。"""
    fd, path = tempfile.mkstemp(suffix='.bin', prefix='raw_')
    try:
        os.write(fd, b'raw bytes')
    finally:
        os.close(fd)                 # 必须自己关，否则句柄泄漏
    print('  mkstemp 路径', Path(path).name)
    print('  内容', Path(path).read_bytes())
    os.unlink(path)
    print('  已删除', not Path(path).exists())

    d = tempfile.mkdtemp(prefix='work_')
    print('  mkdtemp 目录', Path(d).name)
    (Path(d) / 'f.txt').write_text('x', encoding='utf-8')
    print('  里面有', [p.name for p in Path(d).iterdir()])
    shutil.rmtree(d)                 # 必须自己删，不会自动清理
    print('  手工 rmtree 后存在？', Path(d).exists())

    print('  什么时候用 mkstemp：需要把 fd 传给 C 扩展、或用 os.fdopen 包装')
    print('  → 日常更推荐 TemporaryFile / NamedTemporaryFile 的上下文管理器')


def demo_why_not_fixed_name():
    """为什么不能自己拼固定名字的临时文件。"""
    print('  错误示范（不要这么做）：')
    print('    open(f"/tmp/myapp_{os.getpid()}.tmp", "w")')
    print('  问题：')
    print('    1. 并发冲突：同一进程多次调用、多线程并发会互相覆盖')
    print('    2. 符号链接攻击：攻击者预先建同名符号链接，你的写入会落到')
    print('       他指定的文件上（经典的 symlink race 漏洞）')
    print('    3. 权限问题：自己创建的默认权限可能过宽，别人可读')
    print('  正确做法：tempfile 用 O_CREAT|O_EXCL 原子创建，文件已存在就换名重试')
    print('            POSIX 上还会把权限限制为 0o600（仅所有者可读写）')

    # 实测权限：POSIX 上应为 0o600，Windows 上 st_mode 只是模拟值
    fd, path = tempfile.mkstemp()
    st = os.stat(path)
    os.close(fd)
    mode = oct(st.st_mode)[-3:]
    print(f'  实测 mkstemp 创建的文件权限位为 {mode}')
    if os.name == 'nt':
        print('    → Windows 上 st_mode 是模拟出来的，不代表真实 ACL；')
        print('      实际保护靠 %TEMP% 目录本身的用户权限（仅当前用户可访问）')
    else:
        print('    → POSIX 上是 0o600，仅所有者可读写 ✓')
    os.unlink(path)

    # 实测并发安全性：同时创建 50 个不会有重名
    names = set()
    paths = []
    for _ in range(50):
        fd, p = tempfile.mkstemp()
        os.close(fd)
        names.add(p)
        paths.append(p)
    print(f'  连续创建 50 个临时文件，唯一名字 {len(names)} 个 → 无冲突')
    for p in paths:
        os.unlink(p)


def demo_real_use():
    """典型用法：原子写入（先写临时文件再 rename）。"""
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / 'config.json'
        target.write_text('{"version": 1}', encoding='utf-8')
        print('  初始内容', target.read_text(encoding='utf-8'))

        # 原子替换：Windows 上 os.replace 是原子的
        new_content = '{"version": 2, "added": true}'
        fd, tmp = tempfile.mkstemp(dir=td, suffix='.tmp')
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                f.write(new_content)
                f.flush()
                os.fsync(f.fileno())      # 确保落盘
            os.replace(tmp, target)       # 原子替换
        except Exception:
            os.unlink(tmp)
            raise
        print('  原子替换后', target.read_text(encoding='utf-8'))
        print('  目录里只剩目标文件？',
              [p.name for p in Path(td).iterdir()])
        print('  → 关键点：临时文件必须和目标在同一目录（同一文件系统），')
        print('    否则 os.replace 会跨盘失败')

    # 另一个典型用法：测试时造隔离环境
    with tempfile.TemporaryDirectory() as home:
        fake_home = Path(home)
        (fake_home / '.config').mkdir()
        (fake_home / '.config' / 'app.conf').write_text('k=v', encoding='utf-8')
        old = os.environ.get('HOME')
        os.environ['HOME'] = home
        print('  模拟 HOME 指向临时目录', os.environ['HOME'] == home)
        print('  读到配置',
              (Path(os.environ['HOME']) / '.config' / 'app.conf')
              .read_text(encoding='utf-8'))
        if old is not None:
            os.environ['HOME'] = old
        else:
            os.environ.pop('HOME', None)
        print('  已还原 HOME')


def demo_temp_dir_choice():
    """选择临时目录位置。"""
    print('  默认位置 gettempdir()  ', tempfile.gettempdir())
    print('  环境变量优先级（Linux）：TMPDIR > TEMP > TMP > /tmp')
    print('  环境变量（Windows）    ：TEMP > TMP > C:\\TEMP')

    for env in ['TMPDIR', 'TEMP', 'TMP']:
        print(f'    {env:<7} = {os.environ.get(env)}')

    print('  大文件建议用 dir= 指定到空间充足的盘：')
    total, used, free = shutil.disk_usage(tempfile.gettempdir())
    print(f'    临时目录所在盘可用 {free / 1024 ** 3:.2f} GB')
    print('  不要假设临时目录一定有空间（容器里常被限制成内存盘 tmpfs）')
    print('  容器场景：/tmp 可能很小，几 GB 的文件请写到挂载卷')


def main():
    print('=== 1. TemporaryDirectory ===')
    demo_temporary_directory()
    print('=== 2. NamedTemporaryFile ===')
    demo_named_file()
    print('=== 3. TemporaryFile 与 SpooledTemporaryFile ===')
    demo_anonymous_file()
    print('=== 4. mkstemp / mkdtemp ===')
    demo_mkstemp()
    print('=== 5. 为什么不能用固定名字 ===')
    demo_why_not_fixed_name()
    print('=== 6. 典型用法：原子写入 ===')
    demo_real_use()
    print('=== 7. 临时目录位置的选择 ===')
    demo_temp_dir_choice()


if __name__ == '__main__':
    main()
