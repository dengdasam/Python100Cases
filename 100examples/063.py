try:
    import tkinter          # 图形界面示例需要 tkinter，部分精简版 Python 未安装
except ImportError:
    print('[跳过] 本示例需要 tkinter（Python 标准库图形模块），当前环境不可用。')
    print('       macOS 可用 brew install python-tk；Linux 可用 apt install python3-tk。')
    raise SystemExit(0)

if __name__ == '__main__':
    from tkinter import *
    x = 360
    y = 160
    top = y - 30
    bottom = y - 30
    
    canvas = Canvas(width = 400,height = 600,bg = 'white')
    for i in range(20):
        canvas.create_oval(250 - top,250 - bottom,250 + top,250 + bottom)
        top -= 5
        bottom += 5
    canvas.pack()
    mainloop()
