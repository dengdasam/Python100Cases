import sys as _sys

# ---- 交互式辅助 ----
# python 094.py          -> 与原示例一致，等待键盘输入
# python 094.py --demo   -> 用脚本内置的示例输入自动跑完（便于批量校验 / CI）
_DEMO = _sys.argv[1:] == ['--demo']
_DEMO_INPUTS = ['2026', 'a', '37', 'y', 'a', '37']


def _prompt(tip=''):
    if _DEMO:
        value = _DEMO_INPUTS.pop(0) if _DEMO_INPUTS else ''
        print('{}{}'.format(tip, value))
        return value
    return input(tip)


if __name__ == '__main__':
    import time
    import random
    
    play_it = _prompt('do you want to play it.(\'y\' or \'n\')')
    while play_it == 'y':
        c = _prompt('input a character:\n')
        i = random.randint(0,2**32) % 100
        print ('please input number you guess:\n')
        start = time.clock()
        a = time.time()
        guess = int(_prompt('input your guess:\n'))
        while guess != i:
            if guess > i:
                print('please input a little smaller')
                guess = int(_prompt('input your guess:\n'))
            else:
                print('please input a little bigger')
                guess = int(_prompt('input your guess:\n'))
        end = time.clock()
        b = time.time()
        var = (end - start) / 18.2
        print (var)
        # print 'It took you %6.3 seconds' % time.difftime(b,a))
        if var < 15:
            print ('you are very clever!')
        elif var < 25:
            print ('you are normal!')
        else:
            print ('you are stupid!')
        print ('Congradulations')
        print ('The number you guess is %d' % i)
        play_it = _prompt('do you want to play it.')
