# 题目：路径处理与环境变量
# pathlib 从 Python 3.4 起就是处理路径的首选，比 os.path 更直观：
#   os.path.join(a, b)   ->  Path(a) / b
#   os.path.dirname(p)   ->  p.parent
#   os.path.splitext(p)  ->  (p.stem, p.suffix)
#
# 但要注意 Path 的几个「坑」：
#   - p.parent 只取一级，要递归上溯得用 p.parents
#   - / 运算符会重置：Path('a') / '/b' == Path('/b')
#   - 相对路径基准是「当前工作目录」而不是脚本所在目录，两者不同

import os
import sys
from pathlib import Path


def demo_basic():
    # 用 PurePosixPath 演示「路径语义」，在 Windows 上也是标准的 / 分隔
    from pathlib import PurePosixPath
    p = PurePosixPath('/home/user/docs/report.final.pdf')
    print('  路径        :', p)
    print('  name        :', p.name)
    print('  stem        :', p.stem, '(只去掉最后一个后缀)')
    print('  suffix      :', p.suffix)
    print('  suffixes    :', p.suffixes)
    print('  parent      :', p.parent)
    print('  parents[0]  :', p.parents[0])
    print('  parents[2]  :', p.parents[2])
    print('  parts       :', p.parts)
    print('  is_absolute :', p.is_absolute())
    print()
    print('  当前平台的本地路径:', Path('data/raw/a.csv'))


def demo_join_traps():
    from pathlib import PurePosixPath, PureWindowsPath
    print('  正常拼接     :', PurePosixPath('data') / 'raw' / 'a.csv')
    print('  绝对路径重置 :', PurePosixPath('data') / '/etc/passwd', ' <- 前面的 data 被丢掉')
    print('  joinpath     :', PurePosixPath('data').joinpath('b.csv'))
    print('  Windows 上同理:', PureWindowsPath('data') / 'C:/Windows', ' <- 盘符会重置')
    print('  安全拼接     :', os.path.join('data', 'a.csv'))
    print()


def demo_workdir():
    """脚本所在目录 vs 当前工作目录，这是最容易搞混的一对。"""
    here = Path(__file__).resolve()
    print('  __file__            :', __file__)
    print('  脚本所在目录        :', here.parent)
    print('  脚本文件名          :', here.name)
    print('  当前工作目录 (cwd)  :', Path.cwd())
    print('  两者相同?           :', here.parent == Path.cwd())
    print()
    print('  读脚本旁边的文件应该用: Path(__file__).parent / "data.txt"')
    print('  而不是:                 Path("data.txt")  <- 它依赖 cwd')


def demo_parts_rebuild():
    from pathlib import PurePosixPath
    p = PurePosixPath('/a/b/c/d.txt')
    print('  parts:', p.parts)
    print('  with_name:', p.with_name('e.txt'))
    print('  with_suffix:', p.with_suffix('.csv'))
    print('  with_stem:', p.with_stem('renamed') if sys.version_info >= (3, 9) else '(需要 3.9+)')
    print('  丢掉最后两级:', p.parents[1])
    print()


def demo_env():
    print('  常用环境变量:')
    for key in ('HOME', 'USERPROFILE', 'PATH', 'PYTHONPATH', 'VIRTUAL_ENV'):
        val = os.environ.get(key)
        if val is None:
            print(f'    {key:14} = (未设置)')
        elif key == 'PATH':
            parts = val.split(os.pathsep)
            print(f'    {key:14} = {len(parts)} 个目录，前 2 个: {parts[:2]}')
        else:
            print(f'    {key:14} = {val}')
    print()


def demo_env_api():
    os.environ['MY_DEMO_KEY'] = 'hello'
    print('  设置后读取        :', os.environ['MY_DEMO_KEY'])
    print('  get 带默认值      :', os.environ.get('NOT_EXIST', 'fallback'))
    print('  setdefault        :', os.environ.setdefault('MY_DEMO_KEY', 'ignored'))
    print('  contains 判断     :', 'MY_DEMO_KEY' in os.environ)

    # pop 可以带默认值，避免 KeyError
    print('  pop 取值并删除    :', os.environ.pop('MY_DEMO_KEY', None))
    print('  pop 不存在带默认  :', os.environ.pop('MY_DEMO_KEY', '已删除'))
    print()


def demo_expand():
    """展开 ~ 和环境变量，写可移植脚本时必须做。"""
    raw = os.path.join('~', 'projects', 'demo.txt')
    print('  原始  :', raw)
    print('  展开~ :', os.path.expanduser(raw))
    os.environ['DEMO_ROOT'] = str(Path.home())
    print('  展开$ :', os.path.expandvars('$DEMO_ROOT/projects/demo.txt'))
    print('  组合  :', Path(os.path.expandvars('$DEMO_ROOT/data')).expanduser())
    del os.environ['DEMO_ROOT']
    print()


def ensure_dir(path):
    """递归建目录，已存在不报错——这是最常用的文件操作前置。"""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


if __name__ == '__main__':
    print('=== Path 的各部分 ===')
    demo_basic()

    print('=== 拼接的陷阱 ===')
    demo_join_traps()

    print('=== 脚本目录 vs 工作目录 ===')
    demo_workdir()

    print('=== 修改路径片段 ===')
    demo_parts_rebuild()

    print('=== 环境变量读取 ===')
    demo_env()

    print('=== 环境变量增删改 ===')
    demo_env_api()

    print('=== 路径展开 ===')
    demo_expand()

    print('=== 建目录（幂等）===')
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        target = Path(td) / 'a' / 'b' / 'c'
        ensure_dir(target)
        ensure_dir(target)          # 第二次调用不报错
        print('  已创建:', target)
        print('  存在:', target.exists(), ' 是目录:', target.is_dir())
        print('  再确保一次仍成功（exist_ok=True）')
    print()

    print('=== 跨平台路径分隔符 ===')
    print('  os.sep        :', repr(os.sep))
    print('  os.pathsep    :', repr(os.pathsep))
    print('  os.linesep    :', repr(os.linesep))
    print('  平台          :', sys.platform)
