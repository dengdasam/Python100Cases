# 题目：N 皇后
# 在 N×N 棋盘上放 N 个皇后，任意两个不能同行、同列、同对角线。
#
# 逐行放置就自动避免了同行冲突，剩下只需检查列和两条对角线。
# 两条对角线的判定可以用下标差/和做键，做到 O(1)：
#   主对角线（左上到右下）：row - col 相同
#   副对角线（右上到左下）：row + col 相同


def solve_n_queens(n):
    """返回所有解的棋盘布局（每行皇后所在列号组成的列表）。"""
    solutions = []
    cols = set()
    diag1 = set()      # row - col
    diag2 = set()      # row + col
    queens = []        # queens[r] = c

    def back(row):
        if row == n:
            solutions.append(queens[:])
            return
        for col in range(n):
            d1, d2 = row - col, row + col
            if col in cols or d1 in diag1 or d2 in diag2:
                continue                       # 剪枝：这个位置不安全
            cols.add(col)
            diag1.add(d1)
            diag2.add(d2)
            queens.append(col)

            back(row + 1)

            queens.pop()                       # 撤销
            cols.discard(col)
            diag1.discard(d1)
            diag2.discard(d2)

    back(0)
    return solutions


def count_n_queens(n):
    """只数个数，省掉存棋盘的开销。"""
    cols, d1, d2 = set(), set(), set()
    total = 0

    def back(row):
        nonlocal total
        if row == n:
            total += 1
            return
        for col in range(n):
            if col in cols or row - col in d1 or row + col in d2:
                continue
            cols.add(col)
            d1.add(row - col)
            d2.add(row + col)
            back(row + 1)
            cols.remove(col)
            d1.remove(row - col)
            d2.remove(row + col)

    back(0)
    return total


def show(solution):
    n = len(solution)
    lines = []
    for r in range(n):
        lines.append(''.join('Q' if solution[r] == c else '.' for c in range(n)))
    return lines


def solve_bitmask(n):
    """位运算版：用整数的二进制位表示列的占用状态，比集合快得多。
    N=8 时能明显看出差距。"""
    results = []

    def back(row, cols, d1, d2, queens):
        if row == n:
            results.append(queens[:])
            return
        # 可放位置 = 所有列 & ~已占列 & ~已占主对角 & ~已占副对角
        avail = ((1 << n) - 1) & ~(cols | d1 | d2)
        while avail:
            bit = avail & -avail           # 取最低位的 1
            avail ^= bit                   # 清掉它
            col = bit.bit_length() - 1
            queens.append(col)
            # 对角线的占用状态每下一行整体左/右移一位
            back(row + 1, cols | bit, ((d1 | bit) << 1) & ((1 << n) - 1), (d2 | bit) >> 1, queens)
            queens.pop()

    back(0, 0, 0, 0, [])
    return results


if __name__ == '__main__':
    print('=== N 皇后解的数量 ===')
    for n in range(1, 9):
        print(f'  N={n}: {count_n_queens(n)} 个解')
    print()

    n = 6
    sols = solve_n_queens(n)
    print(f'=== N={n} 的全部 {len(sols)} 个解 ===')
    for idx, s in enumerate(sols, 1):
        print(f'第 {idx} 个解，列号 {s}:')
        for line in show(s):
            print('  ' + line)
    print()

    print('=== 8 皇后第一个解 ===')
    first = solve_n_queens(8)[0]
    print('列号:', first)
    for line in show(first):
        print('  ' + line)
    print()

    print('=== 位运算版本校验 ===')
    for n in range(1, 9):
        a = len(solve_n_queens(n))
        b = len(solve_bitmask(n))
        print(f'  N={n}: 集合版 {a}，位运算版 {b}，一致 {a == b}')
    print()

    print('已知序列 (OEIS A000170): 1, 0, 0, 2, 10, 4, 40, 92')
    print('本例结果          :', [count_n_queens(n) for n in range(1, 9)])
