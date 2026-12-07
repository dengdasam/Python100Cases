try:
    import tkinter          # 图形界面示例需要 tkinter，部分精简版 Python 未安装
except ImportError:
    print('[跳过] 本示例需要 tkinter（Python 标准库图形模块），当前环境不可用。')
    print('       macOS 可用 brew install python-tk；Linux 可用 apt install python3-tk。')
    raise SystemExit(0)

if __name__ == '__main__':
    from tkinter import *
    canvas = Canvas(width = 400,height = 600,bg = 'white')
    left = 20
    right = 50
    top = 50
    num = 15
    for i in range(num):
        canvas.create_oval(250 - right,250 - left,250 + right,250 + left)
        canvas.create_oval(250 - 20,250 - top,250 + 20,250 + top)
        canvas.create_rectangle(20 - 2 * i,20 - 2 * i,10 * (i + 2),10 * ( i + 2))
        right += 5
        left += 5
        top += 10

    canvas.pack()
    mainloop()
