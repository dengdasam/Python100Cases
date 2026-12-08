# 实例131：归并排序
#
# 题目：用分治法实现归并排序，并说明它为什么是稳定的。
#
# 程序分析：不断把数组二分，直到每段只剩一个元素（天然有序），再两两合并。
#           合并时「左边取等号优先」即可保证稳定。
#           时间复杂度稳定为 O(n log n)，代价是需要 O(n) 额外空间。

def merge_sort(nums):
    if len(nums) <= 1:
        return nums[:]

    mid = len(nums) // 2
    left = merge_sort(nums[:mid])
    right = merge_sort(nums[mid:])
    return merge(left, right)


def merge(left, right):
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        # 用 <= ：相等时优先取左边，保证稳定性
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    # 把剩下的一整段接上
    result.extend(left[i:])
    result.extend(right[j:])
    return result


data = [38, 27, 43, 3, 9, 82, 10]
print('原始:', data)
print('结果:', merge_sort(data))

# 1) 展示分解与合并过程
def merge_sort_trace(nums, depth=0):
    indent = '  ' * depth
    if len(nums) <= 1:
        print(f'{indent}单元素 {nums}')
        return nums[:]
    mid = len(nums) // 2
    print(f'{indent}拆分 {nums} -> {nums[:mid]} | {nums[mid:]}')
    left = merge_sort_trace(nums[:mid], depth + 1)
    right = merge_sort_trace(nums[mid:], depth + 1)
    merged = merge(left, right)
    print(f'{indent}合并 {left} + {right} = {merged}')
    return merged


print('\n完整过程:')
merge_sort_trace(data)

# 2) 稳定性验证
def merge_by_key(items):
    if len(items) <= 1:
        return items[:]
    mid = len(items) // 2
    left = merge_by_key(items[:mid])
    right = merge_by_key(items[mid:])
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i][0] <= right[j][0]:        # <= 保证稳定
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


items = [(3, 'a'), (1, 'b'), (3, 'c'), (1, 'd')]
print('\n稳定性验证:')
print('  原顺序:', items)
print('  排序后:', merge_by_key(items), '-> 相等元素保持原顺序')

# 3) 非递归（自底向上）版本，节省递归开销
def merge_sort_bottom_up(nums):
    a = nums[:]
    n = len(a)
    width = 1
    while width < n:
        for start in range(0, n, width * 2):
            mid = min(start + width, n)
            end = min(start + width * 2, n)
            a[start:end] = merge(a[start:mid], a[mid:end])
        width *= 2
    return a


print('\n自底向上版本:', merge_sort_bottom_up(data))
print('与递归版一致:', merge_sort_bottom_up(data) == merge_sort(data))

# 4) 用归并思想求逆序对数量（经典扩展）
def count_inversions(nums):
    """返回 (排序后数组, 逆序对数量)。"""
    if len(nums) <= 1:
        return nums[:], 0
    mid = len(nums) // 2
    left, cnt_l = count_inversions(nums[:mid])
    right, cnt_r = count_inversions(nums[mid:])
    merged = []
    i = j = 0
    cnt = cnt_l + cnt_r
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
            cnt += len(left) - i        # 左边剩余元素都大于 right[j]
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged, cnt


_, inversions = count_inversions([2, 4, 1, 3, 5])
print('\n[2,4,1,3,5] 的逆序对数量:', inversions, '(手动核对: (2,1)(4,1)(4,3) = 3)')
