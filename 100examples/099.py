import os
import tempfile

if __name__ == '__main__':
    # 原示例直接 open('test1.txt')，仓库里没有这两个文件，跑起来必然报 FileNotFoundError。
    # 现在改为在临时目录里生成两个输入文件：
    #   · 示例可以独立运行，不依赖仓库里的任何文件
    #   · 不会在 100examples/ 下留下 test1~3.txt
    #   · 更关键的是：不会因为上次运行的残留文件而改变本次结果
    with tempfile.TemporaryDirectory() as base:
        p1 = os.path.join(base, 'test1.txt')
        p2 = os.path.join(base, 'test2.txt')
        with open(p1, 'w', encoding='utf-8') as fp:
            fp.write('helloworld')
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
