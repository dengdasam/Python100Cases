# 题目：版本号比较
# 版本号比较的坑比想象中多：
#   - 不能按字符串比："1.10" < "1.9" 是 True（字符串），但语义上 1.10 > 1.9
#   - 不能简单转 float：1.2.3 有三个点
#   - 前导零、"1.0" vs "1.0.0" 要视作相等
#   - 预发布标签：1.0.0-alpha < 1.0.0-beta < 1.0.0
#
# 本例实现接近 PEP 440 / SemVer 的核心逻辑，够日常使用。

import re
from functools import cmp_to_key


def parse(v):
    """把版本串拆成 (数字元组, 预发布标识列表)。"""
    v = v.strip().lstrip('vV')          # 允许 "v1.2.3"
    # 主版本 + 可选预发布/构建部分
    m = re.match(r'^([0-9.]*[0-9])(?:[-+._]?(.*))?$', v)
    if not m:
        raise ValueError(f'无法解析版本号: {v!r}')
    main, extra = m.group(1), m.group(2) or ''

    # 数字段：空段当 0 处理，去掉前导零
    if main.startswith('.'):
        raise ValueError(f'版本号不能以 . 开头: {v!r}')
    nums = tuple(int(x) if x else 0 for x in main.split('.'))

    # 预发布标识：按 . 或 - 切，数字段转 int 以便数值比较
    pre = []
    for part in re.split(r'[.\-_]', extra):
        if not part:
            continue
        # 忽略构建元数据（+ 之后的内容按规范不参与比较）
        if part.startswith('build'):
            break
        pre.append(int(part) if part.isdigit() else part.lower())
    return nums, pre


def normalize(nums, length=None):
    """补齐到相同长度，末尾补 0，这样 1.0 == 1.0.0。"""
    if length is None:
        return nums
    return nums + (0,) * (length - len(nums))


def compare(a, b):
    """返回 -1 / 0 / 1。"""
    na, pa = parse(a)
    nb, pb = parse(b)

    # 1. 先比数字段，补零到等长
    n = max(len(na), len(nb))
    na, nb = normalize(na, n), normalize(nb, n)
    if na != nb:
        return -1 if na < nb else 1

    # 2. 数字相同时，没有预发布标签的版本更大
    #    1.0.0 > 1.0.0-rc1
    if not pa and not pb:
        return 0
    if not pa:
        return 1
    if not pb:
        return -1

    # 3. 逐段比预发布标识：数字小于字母，数字按数值比，字母按字典序
    for x, y in zip(pa, pb):
        if x == y:
            continue
        if isinstance(x, int) and isinstance(y, str):
            return -1                    # 数字 < 字符串
        if isinstance(x, str) and isinstance(y, int):
            return 1
        return -1 if x < y else 1

    # 4. 前缀相同时，段数多的更大（1.0.0-alpha < 1.0.0-alpha.1）
    if len(pa) != len(pb):
        return -1 if len(pa) < len(pb) else 1
    return 0


def is_compatible(v, spec):
    """简易语义化约束判断，支持 ^ 和 ~ 两种常用前缀。
    ^1.2.3  -> >=1.2.3, <2.0.0
    ~1.2.3  -> >=1.2.3, <1.3.0
    """
    if spec.startswith('^'):
        base = spec[1:]
        nums, _ = parse(base)
        upper = (nums[0] + 1, 0, 0) if nums[0] > 0 else (0, nums[1] + 1, 0)
        return compare(v, base) >= 0 and compare(v, '.'.join(map(str, upper))) < 0
    if spec.startswith('~'):
        base = spec[1:]
        nums, _ = parse(base)
        upper = (nums[0], nums[1] + 1, 0) if len(nums) >= 2 else (nums[0] + 1, 0, 0)
        return compare(v, base) >= 0 and compare(v, '.'.join(map(str, upper))) < 0
    return compare(v, spec) == 0


def sort_versions(versions, reverse=False):
    """直接给 sorted 传 key 不好写，用 cmp_to_key 最直观。"""
    return sorted(versions, key=cmp_to_key(compare), reverse=reverse)


def bump(v, part='patch'):
    """版本升级：patch -> 1.2.4，minor -> 1.3.0，major -> 2.0.0。"""
    nums, pre = parse(v)
    nums = list(normalize(nums, 3))
    if part == 'patch':
        nums[2] += 1
    elif part == 'minor':
        nums[1] += 1
        nums[2] = 0
    elif part == 'major':
        nums[0] += 1
        nums[1] = nums[2] = 0
    else:
        raise ValueError(f'未知的升级类型: {part}')
    return '.'.join(map(str, nums))


if __name__ == '__main__':
    print('=== 字符串比较为什么不行 ===')
    print('  "1.10" < "1.9"  ->', '1.10' < '1.9', '（按字符串比，逐字符）')
    print('  语义上 1.10 应该 > 1.9: compare 结果 =', compare('1.10', '1.9'))
    print()

    print('=== 基本比较 ===')
    pairs = [
        ('1.2.3', '1.2.4'),
        ('1.10.0', '1.9.0'),
        ('1.0', '1.0.0'),
        ('v1.2.3', '1.2.3'),
        ('1.0.0', '1.0.0-alpha'),
        ('1.0.0-alpha', '1.0.0-beta'),
        ('1.0.0-alpha.1', '1.0.0-alpha'),
        ('1.0.0-rc.1', '1.0.0'),
        ('2.0.0', '10.0.0'),
        ('1.2.3.0', '1.2.3'),
    ]
    for a, b in pairs:
        r = compare(a, b)
        sym = {-1: '<', 0: '=', 1: '>'}[r]
        print(f'  {a:16} {sym} {b}')
    print()

    print('=== 解析结构 ===')
    for v in ['1.2.3', 'v2.0.0-rc.1', '1.0.0-beta.2', '1.2.3.4']:
        nums, pre = parse(v)
        print(f'  {v:16} -> 数字段 {nums}, 预发布 {pre}')
    print()

    print('=== 排序 ===')
    versions = ['1.10.0', '1.9.0', '1.2.3', '2.0.0-rc.1', '2.0.0',
                '1.2.3-alpha', '1.2.3-beta.1', '1.2.3.1']
    print('  原始:', versions)
    print('  升序:', sort_versions(versions))
    print('  降序:', sort_versions(versions, reverse=True))
    print()

    print('=== 语义化约束 ===')
    cases = [
        ('1.2.5', '^1.2.3'), ('1.9.9', '^1.2.3'), ('2.0.0', '^1.2.3'),
        ('1.2.9', '~1.2.3'), ('1.3.0', '~1.2.3'),
        ('1.2.3', '1.2.3'), ('1.2.4', '1.2.3'),
    ]
    for v, spec in cases:
        print(f'  {v:8} 满足 {spec:8} ? {is_compatible(v, spec)}')
    print()

    print('=== 版本升级 ===')
    for part in ('patch', 'minor', 'major'):
        print(f'  1.2.3 --{part}--> {bump("1.2.3", part)}')
    print(f'  1.2.3 --patch--> {bump("1.2.3", "patch")}')
    print(f'  1.2.9 --minor--> {bump("1.2.9", "minor")}')
    print(f'  9.9.9 --major--> {bump("9.9.9", "major")}')
    print()

    print('=== 边界与异常 ===')
    for v in ['1.2.3', '1.2.3', '01.02.03', '1..3', '.1.2']:
        try:
            print(f'  {v:10} -> {parse(v)}')
        except ValueError as e:
            print(f'  {v:10} -> 异常: {e}')
    print()

    print('=== 传递性检查 ===')
    a, b, c = '1.2.3', '1.5.0', '2.0.0'
    print(f'  {a} < {b}:', compare(a, b) < 0)
    print(f'  {b} < {c}:', compare(b, c) < 0)
    print(f'  则 {a} < {c}:', compare(a, c) < 0, '（比较关系可传递）')
