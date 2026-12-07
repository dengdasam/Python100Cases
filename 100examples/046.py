import sys as _sys

# ---- 交互式辅助 ----
# python 046.py          -> 与原示例一致，等待键盘输入
# python 046.py --demo   -> 用脚本内置的示例输入自动跑完（便于批量校验 / CI）
_DEMO = _sys.argv[1:] == ['--demo']
_DEMO_INPUTS = ['3', '4', '5', 'abc', '6']


def _prompt(tip=''):
    if _DEMO:
        if not _DEMO_INPUTS:            # 示例输入用尽则结束，避免 while True 死循环
            raise SystemExit(0)
        value = _DEMO_INPUTS.pop(0)
        print('{}{}'.format(tip, value))
        return value
    return input(tip)


while True:
    try:
        n = float(_prompt('输入一个数字：'))
    except SystemExit:
        raise
    except:
        print('输入错误')
        continue
    dn = n ** 2
    print('其平方为：', dn)
    if dn < 50:
        print('平方小于50，退出')
        break
