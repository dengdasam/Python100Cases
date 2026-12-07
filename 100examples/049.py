import sys as _sys

# ---- 交互式辅助 ----
# python 049.py          -> 与原示例一致，等待键盘输入
# python 049.py --demo   -> 用脚本内置的示例输入自动跑完（便于批量校验 / CI）
_DEMO = _sys.argv[1:] == ['--demo']
_DEMO_INPUTS = ['1', '2']


def _prompt(tip=''):
    if _DEMO:
        value = _DEMO_INPUTS.pop(0) if _DEMO_INPUTS else ''
        print('{}{}'.format(tip, value))
        return value
    return input(tip)


Max=lambda x,y:x*(x>=y)+y*(y>x)
Min=lambda x,y:x*(x<=y)+y*(y<x)

a=int(_prompt('1:'))
b=int(_prompt('2:'))

print(Max(a,b))
print(Min(a,b))
