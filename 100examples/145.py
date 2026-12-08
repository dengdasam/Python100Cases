# 题目：最长公共子序列（LCS）与编辑距离
# 两道都是「两个字符串」的二维 DP，状态定义几乎一样：
#   dp[i][j] = 考虑 a 的前 i 个字符和 b 的前 j 个字符时的答案
# 区别只在字符相等/不等时怎么转移。


def lcs_length(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n], dp


def lcs_string(a, b):
    """回溯 dp 表还原一个具体的 LCS。"""
    _, dp = lcs_length(a, b)
    i, j = len(a), len(b)
    out = []
    while i > 0 and j > 0:
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1])
            i -= 1
            j -= 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return ''.join(reversed(out))


def lcs_table_print(a, b):
    _, dp = lcs_length(a, b)
    header = '      ' + '  '.join(['_'] + list(b))
    lines = [header]
    for i, row in enumerate(dp):
        label = '_' if i == 0 else a[i - 1]
        lines.append(f'{label:<4}' + '  '.join(str(x) for x in row))
    return '\n'.join(lines)


def edit_distance(a, b):
    """把 a 改成 b 的最少操作数（插入/删除/替换各算 1 次）。"""
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i                     # 全删
    for j in range(n + 1):
        dp[0][j] = j                     # 全插
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                dp[i][j] = 1 + min(dp[i - 1][j],        # 删除
                                   dp[i][j - 1],        # 插入
                                   dp[i - 1][j - 1])    # 替换
    return dp[m][n], dp


def edit_ops(a, b):
    """还原具体操作序列，便于理解转移过程。"""
    dist, dp = edit_distance(a, b)
    i, j = len(a), len(b)
    ops = []
    while i > 0 or j > 0:
        if i > 0 and j > 0 and a[i - 1] == b[j - 1] and dp[i][j] == dp[i - 1][j - 1]:
            i -= 1
            j -= 1
        elif i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + 1:
            ops.append(f'替换 {a[i - 1]}->{b[j - 1]}')
            i -= 1
            j -= 1
        elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:
            ops.append(f'删除 {a[i - 1]}')
            i -= 1
        else:
            ops.append(f'插入 {b[j - 1]}')
            j -= 1
    return dist, ops[::-1]


def longest_palindrome_subseq(s):
    """最长回文子序列 = s 与 reverse(s) 的 LCS，一步转换省掉一道题。"""
    return lcs_length(s, s[::-1])[0]


if __name__ == '__main__':
    print('=== 最长公共子序列 ===')
    pairs = [('ABCBDAB', 'BDCABA'), ('abcde', 'ace'), ('abc', 'def'), ('', 'abc')]
    for a, b in pairs:
        length = lcs_length(a, b)[0]
        print(f'  {a!r:10} 与 {b!r:10} -> 长度 {length}，一个解 {lcs_string(a, b)!r}')
    print()

    print('dp 表（*_* 里 ABCBDAB × BDCABA）:')
    print(lcs_table_print('ABCBDAB', 'BDCABA'))
    print()

    print('=== 编辑距离 ===')
    cases = [('kitten', 'sitting'), ('horse', 'ros'), ('intention', 'execution'), ('', 'abc')]
    for a, b in cases:
        dist, ops = edit_ops(a, b)
        print(f'  {a!r:12} -> {b!r:12} 距离 {dist}')
        if ops:
            print('    操作:', ' | '.join(ops))
    print()

    print('=== 最长回文子序列 ===')
    for s in ('bbbab', 'cbbd', 'a', 'abcba'):
        print(f'  {s!r:8} -> {longest_palindrome_subseq(s)}')
    print()

    # 用动态规划验证 LCS 的两个基本性质
    a, b = 'ABCBDAB', 'BDCABA'
    n = lcs_length(a, b)[0]
    print('性质检查:')
    print('  LCS(a,b) == LCS(b,a)      :', n == lcs_length(b, a)[0])
    print('  LCS(a,a) == len(a)        :', lcs_length(a, a)[0] == len(a))
    print('  LCS(a,"") == 0            :', lcs_length(a, '')[0] == 0)
    print('  LCS 长度 <= min(len)      :', n <= min(len(a), len(b)))
