import sys as _sys

# ---- 交互式辅助 ----
# python 002.py          -> 与原示例一致，等待键盘输入
# python 002.py --demo   -> 用脚本内置的示例输入自动跑完（便于批量校验 / CI）
_DEMO = _sys.argv[1:] == ['--demo']
_DEMO_INPUTS = ['80000']


def _prompt(tip=''):
    if _DEMO:
        value = _DEMO_INPUTS.pop(0) if _DEMO_INPUTS else ''
        print('{}{}'.format(tip, value))
        return value
    return input(tip)


profit=int(_prompt('Show me the money: '))
bonus=0
thresholds=[100000,100000,200000,200000,400000]
rates=[0.1,0.075,0.05,0.03,0.015,0.01]
for i in range(len(thresholds)):
    if profit<=thresholds[i]:
        bonus+=profit*rates[i]
        profit=0
        break
    else:
        bonus+=thresholds[i]*rates[i]
        profit-=thresholds[i]
bonus+=profit*rates[-1]
print(bonus)

