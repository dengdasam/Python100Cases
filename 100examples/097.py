import os
import sys as _sys
import tempfile

# ---- 交互式辅助 ----
# python 097.py          -> 与原示例一致，等待键盘输入
# python 097.py --demo   -> 用脚本内置的示例输入自动跑完（便于批量校验 / CI）
_DEMO = _sys.argv[1:] == ['--demo']
_DEMO_INPUTS = ['out097.txt', 'hello', 'world', '#']


def _prompt(tip=''):
    if _DEMO:
        value = _DEMO_INPUTS.pop(0) if _DEMO_INPUTS else ''
        print('{}{}'.format(tip, value))
        return value
    return input(tip)


if __name__ == '__main__':
    from sys import stdout
    # --demo 模式把文件写进临时目录，跑完自动删除，不污染仓库；
    # 交互模式下仍按用户输入的文件名创建，与原始示例行为一致。
    with tempfile.TemporaryDirectory() as tmp:
        filename = _prompt('输入文件名:\n')
        if _DEMO:
            filename = os.path.join(tmp, filename)
        fp = open(filename, "w")
        ch = _prompt('输入字符串:\n')
        while ch != '#':
            fp.write(ch)
            stdout.write(ch)
            ch = _prompt('')
        fp.close()
