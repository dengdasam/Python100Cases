import sys as _sys

# ---- 交互式辅助 ----
# python 027.py          -> 与原示例一致，等待键盘输入
# python 027.py --demo   -> 用脚本内置的示例输入自动跑完（便于批量校验 / CI）
_DEMO = _sys.argv[1:] == ['--demo']
_DEMO_INPUTS = ['abcde']


def _prompt(tip=''):
    if _DEMO:
        value = _DEMO_INPUTS.pop(0) if _DEMO_INPUTS else ''
        print('{}{}'.format(tip, value))
        return value
    return input(tip)


def rec(string):
    if len(string)!=1:
        rec(string[1:])
    print(string[0],end='')

rec(_prompt('string here:'))
