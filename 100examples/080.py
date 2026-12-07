# 题目：海滩上有 5 只猴子，摘了一堆桃子。第一只猴子把桃子分成 5 份，多出一个，
#       它扔掉多余的一个，拿走自己的一份；第二只、第三只、第四只、第五只都这样做。
#       问这堆桃子最少有多少个？
#
# 原示例用浮点数累乘（x/4*5+1），结果打印成 3121.0 这样的浮点，
# 且第二行输出的语义不清（把剩余桃子当作答案打印，容易误会）。
# 这里改用整数运算，并直接按「整除」条件枚举验证。
def monkey_peaches(n_monkeys=5):
    """返回满足条件的最少桃子数，以及过程记录。"""
    x = 1
    while True:
        remain = x
        ok = True
        steps = []
        for _ in range(n_monkeys):
            if (remain - 1) % 5 != 0:      # 必须「扔掉1个后能均分5份」
                ok = False
                break
            one = (remain - 1) // 5        # 这只猴子拿走的一份
            remain = remain - 1 - one      # 剩下的 4 份
            steps.append(one)
        if ok:
            return x, steps
        x += 1


if __name__ == '__main__':
    total, steps = monkey_peaches(5)
    print('最少桃子数：', total)
    for i, one in enumerate(steps, 1):
        print(f'  第{i}只猴子拿走 {one} 个')
