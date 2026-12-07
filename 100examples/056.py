try:
    import tkinter          # 图形界面示例需要 tkinter，部分精简版 Python 未安装
except ImportError:
    print('[跳过] 本示例需要 tkinter（Python 标准库图形模块），当前环境不可用。')
    print('       macOS 可用 brew install python-tk；Linux 可用 apt install python3-tk。')
    raise SystemExit(0)

from tkinter import *
canvas=Canvas(width=800,height=600,bg='yellow')
canvas.pack(expand=YES,fill=BOTH)
k=1
j=1
for i in range(26):
    canvas.create_oval(310-k,250-k,310+k,250+k,width=1)
    k+=j
    j+=0.3
mainloop()
