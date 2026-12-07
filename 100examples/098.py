import sys as _sys

# ---- 交互式辅助 ----
# python 098.py          -> 与原示例一致，等待键盘输入
# python 098.py --demo   -> 用脚本内置的示例输入自动跑完（便于批量校验 / CI）
_DEMO = _sys.argv[1:] == ['--demo']
_DEMO_INPUTS = ['out098.txt', 'abc']


def _prompt(tip=''):
    if _DEMO:
        value = _DEMO_INPUTS.pop(0) if _DEMO_INPUTS else ''
        print('{}{}'.format(tip, value))
        return value
    return input(tip)


if __name__ == '__main__':
    fp = open('test.txt','w')
    string = _prompt('please input a string:\n')
    string = string.upper()
    fp.write(string)
    fp = open('test.txt','r')
    print (fp.read())
    fp.close()
