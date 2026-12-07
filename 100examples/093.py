if __name__ == '__main__':
    import time
    # Python 3.8 起 time.clock() 已被移除：计时改用 time.perf_counter()（单调高精度）；
    # 如果只是想要 CPU 时间，可用 time.process_time()。
    start = time.perf_counter()
    for i in range(100):
        print(i)
    end = time.perf_counter()
    print('different is %6.3f' % (end - start))
