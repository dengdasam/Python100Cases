import sys as _sys

# ---- 交互式辅助 ----
# python 066.py          -> 与原示例一致，等待键盘输入
# python 066.py --demo   -> 用脚本内置的示例输入自动跑完（便于批量校验 / CI）
_DEMO = _sys.argv[1:] == ['--demo']
_DEMO_INPUTS = ['3', '1', '2', '5', '4', '0']


def _prompt(tip=''):
    if _DEMO:
        value = _DEMO_INPUTS.pop(0) if _DEMO_INPUTS else ''
        print('{}{}'.format(tip, value))
        return value
    return input(tip)


raw=[]
for i in range(3):
    x=int(_prompt('int%d: '%(i)))
    raw.append(x)
    
for i in range(len(raw)):
    for j in range(i,len(raw)):
        if raw[i]>raw[j]:
            raw[i],raw[j]=raw[j],raw[i]
print(raw)


raw2=[]
for i in range(3):
    x=int(_prompt('int%d: '%(i)))
    raw2.append(x)
print(sorted(raw2))
