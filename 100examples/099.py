import os

if __name__ == '__main__':
    # 原示例直接 open('test1.txt')，仓库里没有这两个文件，跑起来必然报 FileNotFoundError。
    # 这里改成：文件不存在就先自动生成，保证示例可以独立运行。
    base = os.path.dirname(os.path.abspath(__file__))
    p1 = os.path.join(base, 'test1.txt')
    p2 = os.path.join(base, 'test2.txt')
    if not os.path.exists(p1):
        with open(p1, 'w', encoding='utf-8') as fp:
            fp.write('helloworld')
    if not os.path.exists(p2):
        with open(p2, 'w', encoding='utf-8') as fp:
            fp.write('python100')

    with open(p1, encoding='utf-8') as fp:
        a = fp.read()
    with open(p2, encoding='utf-8') as fp:
        b = fp.read()

    l = sorted(a + b)               # 合并两个文件的字符后排序
    with open(os.path.join(base, 'test3.txt'), 'w', encoding='utf-8') as fp:
        fp.write(''.join(l))

    print('test1.txt ->', a)
    print('test2.txt ->', b)
    print('test3.txt ->', ''.join(l))
