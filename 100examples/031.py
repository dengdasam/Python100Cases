import sys as _sys

# ---- 交互式辅助 ----
# python 031.py          -> 与原示例一致，等待键盘输入
# python 031.py --demo   -> 用脚本内置的示例输入自动跑完（便于批量校验 / CI）
_DEMO = _sys.argv[1:] == ['--demo']
_DEMO_INPUTS = ['t', 'h']


def _prompt(tip=''):
    if _DEMO:
        value = _DEMO_INPUTS.pop(0) if _DEMO_INPUTS else ''
        print('{}{}'.format(tip, value))
        return value
    return input(tip)


weekT={'h':'thursday',
       'u':'tuesday'}
weekS={'a':'saturday',
       'u':'sunday'}
week={'t':weekT,
      's':weekS,
      'm':'monday',
      'w':'wensday',
      'f':'friday'}
a=week[str(_prompt('请输入第一位字母:')).lower()]
if a==weekT or a==weekS:
    print(a[str(_prompt('请输入第二位字母:')).lower()])
else:
    print(a)
