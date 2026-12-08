# 题目：双指针技巧
# 相向双指针（左右夹逼）、快慢双指针、滑动窗口，
# 是数组类题目最常用的三种套路，共同点是都把 O(n^2) 降到 O(n)。


def two_sum_sorted(nums, target):
    """有序数组两数之和：左右夹逼，和偏小就左进，偏大就右退。"""
    i, j = 0, len(nums) - 1
    steps = 0
    while i < j:
        steps += 1
        s = nums[i] + nums[j]
        if s == target:
            return (i, j), steps
        if s < target:
            i += 1
        else:
            j -= 1
    return None, steps


def remove_duplicates(nums):
    """有序数组原地去重：慢指针记写入位置，快指针扫读。返回新长度。"""
    if not nums:
        return 0
    slow = 0
    for fast in range(1, len(nums)):
        if nums[fast] != nums[slow]:
            slow += 1
            nums[slow] = nums[fast]
    return slow + 1


def move_zeros(nums):
    """把所有 0 挪到末尾，保持非零元素相对顺序。"""
    slow = 0
    for fast in range(len(nums)):
        if nums[fast] != 0:
            nums[slow], nums[fast] = nums[fast], nums[slow]
            slow += 1
    return nums


def max_area(height):
    """盛最多水的容器：短板决定容量，所以只移动较矮的那一侧。"""
    i, j = 0, len(height) - 1
    best = 0
    while i < j:
        best = max(best, min(height[i], height[j]) * (j - i))
        if height[i] < height[j]:
            i += 1
        else:
            j -= 1
    return best


def longest_unique_substring(s):
    """无重复字符的最长子串：右边界扩张，遇重复则左边界跳到重复字符之后。"""
    pos = {}
    left = 0
    best = 0
    for right, ch in enumerate(s):
        if ch in pos and pos[ch] >= left:
            left = pos[ch] + 1
        pos[ch] = right
        best = max(best, right - left + 1)
    return best


def min_window_subarray(nums, target):
    """长度最小的连续子数组，其和 >= target。"""
    left = 0
    total = 0
    best = float('inf')
    span = None
    for right, x in enumerate(nums):
        total += x
        while total >= target:
            if right - left + 1 < best:
                best = right - left + 1
                span = (left, right)
            total -= nums[left]
            left += 1
    return (best, span) if span else (0, None)


def three_sum(nums):
    """三数之和为 0：排序后固定第一个数，后两个数用双指针。"""
    nums = sorted(nums)
    res = []
    for i in range(len(nums) - 2):
        if i > 0 and nums[i] == nums[i - 1]:
            continue                       # 跳过重复的第一个数
        if nums[i] > 0:
            break                          # 已排好序，后面不可能凑出 0
        lo, hi = i + 1, len(nums) - 1
        while lo < hi:
            s = nums[i] + nums[lo] + nums[hi]
            if s == 0:
                res.append((nums[i], nums[lo], nums[hi]))
                while lo < hi and nums[lo] == nums[lo + 1]:
                    lo += 1
                while lo < hi and nums[hi] == nums[hi - 1]:
                    hi -= 1
                lo += 1
                hi -= 1
            elif s < 0:
                lo += 1
            else:
                hi -= 1
    return res


if __name__ == '__main__':
    nums = [2, 7, 11, 15, 19, 25]
    pos, steps = two_sum_sorted(nums, 30)
    print(f'两数之和 30 in {nums} -> 下标 {pos}，比较 {steps} 次')
    print()

    a = [1, 1, 2, 2, 2, 3, 4, 4]
    n = remove_duplicates(a)
    print(f'去重 {a[:n]}，新长度 {n}')
    print('移零:', move_zeros([0, 1, 0, 3, 12, 0, 5]))
    print()

    h = [1, 8, 6, 2, 5, 4, 8, 3, 7]
    print(f'柱高 {h} 最多盛水: {max_area(h)}')
    print()

    for s in ['abcabcbb', 'bbbbb', 'pwwkew', '']:
        print(f'最长无重复子串 {s!r:12} 长度 {longest_unique_substring(s)}')
    print()

    print('和>=7 的最短子数组:', min_window_subarray([2, 3, 1, 2, 4, 3], 7))
    print('和>=100 无解      :', min_window_subarray([1, 2, 3], 100))
    print()

    print('三数之和为 0:', three_sum([-1, 0, 1, 2, -1, -4]))
    print('全为正数    :', three_sum([1, 2, 3]))
