# 题目：argparse 命令行参数
# argparse 自动生成 --help、自动报错、自动做类型转换，比手工解析 sys.argv 好太多。
# 四种参数要区分清楚：
#   位置参数      必须给，按顺序
#   可选参数      --name value 或 --name=value
#   开关           store_true，出现即为 True
#   子命令         像 git commit / git push 那样

import argparse
import sys


def build_parser():
    p = argparse.ArgumentParser(
        prog='filetool',
        description='一个演示用的文件处理工具',
        epilog='示例: python 159.py count data/ --ext .py -v',
    )

    # 位置参数：可以是多个（nargs='+'）
    p.add_argument('action', choices=['count', 'list', 'info'],
                   help='要执行的动作')
    p.add_argument('paths', nargs='+', help='一个或多个路径')

    # 可选参数
    p.add_argument('-e', '--ext', default=None,
                   help='按后缀过滤，例如 .py')
    p.add_argument('-n', '--limit', type=int, default=5,
                   help='最多显示几条，默认 5')
    p.add_argument('-v', '--verbose', action='store_true',
                   help='显示详细信息')

    # 互斥组：只能选一个
    g = p.add_mutually_exclusive_group()
    g.add_argument('--sort-by-name', action='store_true', help='按名字排序')
    g.add_argument('--sort-by-size', action='store_true', help='按大小排序')

    # 版本号，注意 action='version' 会自动打印并退出
    p.add_argument('--version', action='version', version='%(prog)s 1.0.0')

    return p


def run(argv=None):
    """把解析和业务分开，方便测试：传入 argv 列表即可。"""
    parser = build_parser()
    args = parser.parse_args(argv)

    order = 'name'
    if args.sort_by_size:
        order = 'size'

    print(f'  动作      : {args.action}')
    print(f'  路径      : {args.paths}')
    print(f'  后缀过滤  : {args.ext or "(不过滤)"}')
    print(f'  条数限制  : {args.limit}')
    print(f'  详细模式  : {args.verbose}')
    print(f'  排序方式  : {order}')
    return args


def capture_error(argv):
    """捕获 argparse 的报错文本，用于演示校验能力。"""
    parser = build_parser()
    import contextlib
    import io
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
            parser.parse_args(argv)
        return None
    except SystemExit:
        return err.getvalue().strip()


def capture_help():
    import contextlib
    import io
    buf = io.StringIO()
    parser = build_parser()
    with contextlib.redirect_stdout(buf):
        try:
            parser.parse_args(['--help'])
        except SystemExit:
            pass
    return buf.getvalue()


if __name__ == '__main__':
    print('=== normal 用法 ===')
    run(['count', 'data/'])
    print()

    run(['list', 'a.py', 'b.py', '--ext', '.py', '-n', '10', '-v'])
    print()

    run(['info', '.', '--sort-by-size'])
    print()

    print('=== 自动生成 --help ===')
    for line in capture_help().strip().splitlines():
        print('  ' + line)
    print()

    print('=== 自动校验：非法参数会直接报错并提示用法 ===')
    bad_cases = [
        ['unknown', 'x'],                     # action 不在 choices 里
        ['count'],                            # 缺位置参数
        ['count', 'a', '-n', 'abc'],          # 类型转换失败
        ['count', 'a', '--sort-by-name', '--sort-by-size'],   # 互斥冲突
    ]
    for argv in bad_cases:
        msg = capture_error(argv)
        # 最后一行才是真正的错误原因，前面都是 usage
        reason = msg.splitlines()[-1].strip() if msg else '(无错误)'
        print(f'  argv={argv}')
        print(f'    -> {reason}')
    print()

    print('=== 默认值 ===')
    args = build_parser().parse_args(['count', 'x'])
    print('  ext:', args.ext, ' limit:', args.limit, ' verbose:', args.verbose)
    print()

    print('=== 类型安全 ===')
    a = build_parser().parse_args(['count', 'x', '-n', '3'])
    print(f'  --limit 3 得到 {a.limit!r}（int 而非 str）')
    print()

    print('=== 短选项可以合并写 ===')
    a = build_parser().parse_args(['list', 'x', '-vn', '7'])
    print(f'  -vn 7 等价于 -v -n 7，得到 verbose={a.verbose}, limit={a.limit}')
