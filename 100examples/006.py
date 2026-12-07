import sys as _sys

# ---- 交互式辅助 ----
# python 006.py          -> 与原示例一致，等待键盘输入
# python 006.py --demo   -> 用脚本内置的示例输入自动跑完（便于批量校验 / CI）
_DEMO = _sys.argv[1:] == ['--demo']
_DEMO_INPUTS = ['10', '10']


def _prompt(tip=''):
    if _DEMO:
        value = _DEMO_INPUTS.pop(0) if _DEMO_INPUTS else ''
        print('{}{}'.format(tip, value))
        return value
    return input(tip)


def Fib(n):
    return 1 if n<=2 else Fib(n-1)+Fib(n-2)
print(Fib(int(_prompt())))
    

target=int(_prompt())
res=0
a,b=1,1
for i in range(target-1):
    a,b=b,a+b
print(a)
