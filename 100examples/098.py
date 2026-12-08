import os
import sys as _sys
import tempfile

# ---- 交互式辅助 ----
# python 098.py          -> 与原示例一致，等待键盘输入
# python 098.py --demo   -> 用脚本内置的示例输入自动跑完（便于批量校验 / CI）
_DEMO = _sys.argv[1:] == ['--demo']
_DEMO_INPUTS = ['abc']


def _prompt(tip=''):
    if _DEMO:
        value = _DEMO_INPUTS.pop(0) if _DEMO_INPUTS else ''
        print('{}{}'.format(tip, value))
        return value
    return input(tip)


if __name__ == '__main__':
    # --demo 模式用临时目录，跑完自动清理；交互模式仍写到当前目录的 test.txt
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, 'test.txt') if _DEMO else 'test.txt'

        fp = open(path, 'w')
        string = _prompt('please input a string:\n')
        string = string.upper()
        fp.write(string)
        fp.close()                  # 写完先关，再以读模式打开

        fp = open(path, 'r')
        print(fp.read())
        fp.close()
