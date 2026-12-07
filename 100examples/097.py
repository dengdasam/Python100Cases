import sys as _sys

# ---- 交互式辅助 ----
# python 097.py          -> 与原示例一致，等待键盘输入
# python 097.py --demo   -> 用脚本内置的示例输入自动跑完（便于批量校验 / CI）
_DEMO = _sys.argv[1:] == ['--demo']
_DEMO_INPUTS = ['out097.txt', 'hello', 'world', '#']


def _prompt(tip=''):
    if _DEMO:
        value = _DEMO_INPUTS.pop(0) if _DEMO_INPUTS else ''
        print('{}{}'.format(tip, value))
        return value
    return input(tip)


if __name__ == '__main__':
    from sys import stdout
    filename = _prompt('输入文件名:\n')
    fp = open(filename,"w")
    ch = _prompt('输入字符串:\n')
    while ch != '#':
        fp.write(ch)
        stdout.write(ch)
        ch = _prompt('')
    fp.close()
