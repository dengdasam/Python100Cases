import sys as _sys

# ---- 交互式辅助 ----
# python 085.py          -> 与原示例一致，等待键盘输入
# python 085.py --demo   -> 用脚本内置的示例输入自动跑完（便于批量校验 / CI）
_DEMO = _sys.argv[1:] == ['--demo']
_DEMO_INPUTS = ['1', 'abc']


def _prompt(tip=''):
    if _DEMO:
        value = _DEMO_INPUTS.pop(0) if _DEMO_INPUTS else ''
        print('{}{}'.format(tip, value))
        return value
    return input(tip)


if __name__ == '__main__':
    zi = int(_prompt('输入一个数字:'))
    n1 = 1
    c9 = 1
    m9 = 9
    sum = 9
    while n1 != 0:
        if sum % zi == 0:
            n1 = 0
        else:
            m9 *= 10
            sum += m9
            c9 += 1
    print ('%d 个 9 可以被 %d 整除 : %d' % (c9,zi,sum))
    r = sum / zi
    print ('%d / %d = %d' % (sum,zi,r))
