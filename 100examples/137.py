# 题目：单调栈——下一个更大元素
# 给定数组，对每个元素找出它右边第一个比它大的数，没有则记 -1。
#
# 暴力解法是每个位置向右扫描，最坏 O(n^2)。
# 单调栈把「还没找到答案的下标」压栈，并让栈内对应的值保持递减：
# 一旦来了个更大的数 x，栈顶那些比 x 小的元素就全部找到了答案，
# 依次弹出并记录，每个下标最多进出栈一次，总复杂度 O(n)。


def next_greater_brute(nums):
    n = len(nums)
    res = []
    for i in range(n):
        found = -1
        for j in range(i + 1, n):
            if nums[j] > nums[i]:
                found = nums[j]
                break
        res.append(found)
    return res


def next_greater(nums):
    res = [-1] * len(nums)
    stack = []          # 存下标，对应值从栈底到栈顶递减
    for i, x in enumerate(nums):
        # x 比栈顶大，说明栈顶元素的「下一个更大」就是 x
        while stack and nums[stack[-1]] < x:
            res[stack.pop()] = x
        stack.append(i)
    return res


def next_greater_circular(nums):
    """环形数组：把数组接一遍变成 2n，下标取模即可。"""
    n = len(nums)
    res = [-1] * n
    stack = []
    for i in range(2 * n):
        x = nums[i % n]
        while stack and nums[stack[-1] % n] < x:
            res[stack.pop() % n] = x
        stack.append(i)
    return res


def next_smaller(nums):
    """对照：下一个更小元素，只需把比较号反过来。"""
    res = [-1] * len(nums)
    stack = []
    for i, x in enumerate(nums):
        while stack and nums[stack[-1]] > x:
            res[stack.pop()] = x
        stack.append(i)
    return res


def daily_temperatures(temps):
    """经典应用题：还要等几天才会更暖。"""
    res = [0] * len(temps)
    stack = []
    for i, t in enumerate(temps):
        while stack and temps[stack[-1]] < t:
            j = stack.pop()
            res[j] = i - j
        stack.append(i)
    return res


if __name__ == '__main__':
    nums = [2, 1, 2, 4, 3]
    print('原数组          :', nums)
    print('下一个更大(暴力):', next_greater_brute(nums))
    print('下一个更大(单调):', next_greater(nums))
    print('下一个更小      :', next_smaller(nums))
    print()

    print('环形数组 [1, 2, 1]:', next_greater_circular([1, 2, 1]))
    print()

    temps = [73, 74, 75, 71, 69, 72, 76, 73]
    print('气温   :', temps)
    print('等几天 :', daily_temperatures(temps))
    print()

    # 递减数组是单调栈的最坏情况：所有元素都留在栈里，但仍是 O(n)
    dec = list(range(1000, 0, -1))
    print('递减 1000 个数，下一个更大全为 -1：', set(next_greater(dec)) == {-1})
