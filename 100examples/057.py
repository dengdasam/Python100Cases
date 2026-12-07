try:
    import tkinter          # 图形界面示例需要 tkinter，部分精简版 Python 未安装
except ImportError:
    print('[跳过] 本示例需要 tkinter（Python 标准库图形模块），当前环境不可用。')
    print('       macOS 可用 brew install python-tk；Linux 可用 apt install python3-tk。')
    raise SystemExit(0)

if __name__ == '__main__':
    from tkinter import *
 
    canvas = Canvas(width=300, height=300, bg='green')   
    canvas.pack(expand=YES, fill=BOTH)                  
    x0 = 263
    y0 = 263
    y1 = 275
    x1 = 275
    for i in range(19):
        canvas.create_line(x0,y0,x0,y1, width=1, fill='red')
        x0 = x0 - 5
        y0 = y0 - 5
        x1 = x1 + 5
        y1 = y1 + 5
 
    x0 = 263
    y1 = 275
    y0 = 263
    for i in range(21):
        canvas.create_line(x0,y0,x0,y1,fill = 'red')
        x0 += 5
        y0 += 5
        y1 += 5
 
    mainloop()
