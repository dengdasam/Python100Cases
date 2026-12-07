import sys as _sys

# ---- 交互式辅助 ----
# python 029.py          -> 与原示例一致，等待键盘输入
# python 029.py --demo   -> 用脚本内置的示例输入自动跑完（便于批量校验 / CI）
_DEMO = _sys.argv[1:] == ['--demo']
_DEMO_INPUTS = ['12321']


def _prompt(tip=''):
    if _DEMO:
        value = _DEMO_INPUTS.pop(0) if _DEMO_INPUTS else ''
        print('{}{}'.format(tip, value))
        return value
    return input(tip)


n=int(_prompt('输入一个正整数：'))
n=str(n)
print('%d位数'%len(n))
print(n[::-1])
