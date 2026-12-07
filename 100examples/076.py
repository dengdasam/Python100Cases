import sys as _sys

# ---- 交互式辅助 ----
# python 002.py          -> 与原示例一致，等待键盘输入
# python 002.py --demo   -> 用脚本内置的示例输入自动跑完（便于批量校验 / CI）
_DEMO = _sys.argv[1:] == ['--demo']
_DEMO_INPUTS = ['10', '20']


def _prompt(tip=''):
    if _DEMO:
        value = _DEMO_INPUTS.pop(0) if _DEMO_INPUTS else ''
        print('{}{}'.format(tip, value))
        return value
    return input(tip)


def peven(n):
    i = 0
    s = 0.0
    for i in range(2,n + 1,2):
        s += 1.0 / i
    return s
 
def podd(n):
    s = 0.0
    for i in range(1, n + 1,2):
        s += 1.0 / i
    return s
 
def dcall(fp,n):
    s = fp(n)
    return s
 
if __name__ == '__main__':
    n = int(_prompt('_prompt a number: '))
    if n % 2 == 0:
        sum = dcall(peven,n)
    else:
        sum = dcall(podd,n)
    print (sum)
