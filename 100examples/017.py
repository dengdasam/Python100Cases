import sys as _sys

# ---- 交互式辅助 ----
# python 017.py          -> 与原示例一致，等待键盘输入
# python 017.py --demo   -> 用脚本内置的示例输入自动跑完（便于批量校验 / CI）
_DEMO = _sys.argv[1:] == ['--demo']
_DEMO_INPUTS = ['abcde']


def _prompt(tip=''):
    if _DEMO:
        value = _DEMO_INPUTS.pop(0) if _DEMO_INPUTS else ''
        print('{}{}'.format(tip, value))
        return value
    return input(tip)


string=_prompt("输入字符串：")
alp=0
num=0
spa=0
oth=0
for i in range(len(string)):
    if string[i].isspace():
        spa+=1
    elif string[i].isdigit():
        num+=1
    elif string[i].isalpha():
        alp+=1
    else:
        oth+=1
print('space: ',spa)
print('digit: ',num)
print('alpha: ',alp)
print('other: ',oth)
