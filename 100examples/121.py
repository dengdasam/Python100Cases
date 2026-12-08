# 实例121：assert 与 __debug__
#
# 题目：理解 assert 的真实用途（开发期自检，而非输入校验），以及 python -O 会移除断言这个坑。
#
# 程序分析：assert 语句会被编译成「如果条件为假就抛 AssertionError」。
#           用 python -O 运行时，所有 assert 会被整体删除——所以不能用它检查
#           那些「必须执行」的逻辑（比如权限校验、参数验证）。

print('__debug__ =', __debug__)
print('（用 python -O xxx.py 运行时这里会是 False）')

# 1) 正确用途：确认「不可能发生」的内部状态
def average(numbers):
    assert len(numbers) > 0, '内部约定：调用方必须保证列表非空'
    return sum(numbers) / len(numbers)


print('平均值:', average([1, 2, 3]))

try:
    average([])
except AssertionError as e:
    print('断言失败:', e)

# 2) 错误用途：用 assert 校验用户输入（-O 下会被移除！）
def bad_validate(age):
    assert age >= 0, '年龄不能为负'      # 危险写法
    return age


# 正确做法：显式抛异常
def good_validate(age):
    if age < 0:
        raise ValueError('年龄不能为负')
    return age


for fn in (bad_validate, good_validate):
    try:
        fn(-1)
    except (AssertionError, ValueError) as e:
        print(f'{fn.__name__}(-1) -> {type(e).__name__}: {e}')

# 3) 断言里不要写有副作用的代码
calls = {'n': 0}


def next_id():
    calls['n'] += 1
    return calls['n']


# 反面教材：-O 模式下 next_id() 根本不会被调用，导致计数错乱
def risky():
    assert next_id() > 0
    return calls['n']


risky()
print('有副作用时调用次数:', calls['n'])

# 4) 用断言做「不可能分支」的标记，帮助静态检查器缩小类型范围
def find_user(users, uid):
    for u in users:
        if u['id'] == uid:
            return u
    assert False, f'前置条件不满足：用户 {uid} 一定存在'


users = [{'id': 1, 'name': '张三'}]
print(find_user(users, 1))

# 5) 测试里 assert 才是主角（pytest 也基于它）
assert average([2, 4]) == 3
print('测试断言通过')
