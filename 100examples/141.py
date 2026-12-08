# 题目：层序遍历的进阶应用
# 层序本身很简单，真正有用的是在「按层处理」的骨架上加东西：
# 右视图、锯齿序、每层平均值、最大宽度、最小深度都靠它。

from collections import deque


class TreeNode:
    # next 用于「填充右侧指针」那道题，其余函数用不到
    __slots__ = ('val', 'left', 'right', 'next')

    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right
        self.next = None


def build(values):
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    q = deque([root])
    i = 1
    while q and i < len(values):
        node = q.popleft()
        if i < len(values) and values[i] is not None:
            node.left = TreeNode(values[i])
            q.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i])
            q.append(node.right)
        i += 1
    return root


def levels(root):
    """通用骨架：每轮取完当前队列里的全部节点，即为一层。"""
    if not root:
        return []
    res, q = [], deque([root])
    while q:
        size = len(q)
        cur = []
        for _ in range(size):
            node = q.popleft()
            cur.append(node.val)
            if node.left:
                q.append(node.left)
            if node.right:
                q.append(node.right)
        res.append(cur)
    return res


def right_side_view(root):
    """每层最后一个节点就是从右侧看到的。"""
    return [layer[-1] for layer in levels(root)]


def left_side_view(root):
    return [layer[0] for layer in levels(root)]


def zigzag(root):
    """锯齿序：偶数层正序，奇数层倒序。"""
    out = []
    for i, layer in enumerate(levels(root)):
        out.extend(layer if i % 2 == 0 else reversed(layer))
    return out


def level_averages(root):
    avg = []
    for layer in levels(root):
        # 用 Fraction 思维写出精确均值，这里按两位小数展示
        avg.append(round(sum(layer) / len(layer), 2))
    return avg


def min_depth(root):
    """最小深度必须到叶子，不能遇到 None 就返回。"""
    if not root:
        return 0
    q = deque([(root, 1)])
    while q:
        node, d = q.popleft()
        if not node.left and not node.right:
            return d
        if node.left:
            q.append((node.left, d + 1))
        if node.right:
            q.append((node.right, d + 1))
    return 0


def width(root):
    """最大宽度：把空节点也编上号，宽度 = 最右编号 - 最左编号 + 1。"""
    if not root:
        return 0
    best = 0
    q = deque([(root, 0)])
    while q:
        level = [q.popleft() for _ in range(len(q))]
        best = max(best, level[-1][1] - level[0][1] + 1)
        nxt = deque()
        for node, idx in level:
            if node.left:
                nxt.append((node.left, idx * 2))
            if node.right:
                nxt.append((node.right, idx * 2 + 1))
        q = nxt
    return best


def connect_next(root):
    """填充每个节点的 next 指针，返回 [(val, next_val)] 便于观察。"""
    if not root:
        return []
    q = deque([root])
    pairs = []
    while q:
        level = [q.popleft() for _ in range(len(q))]
        for i, node in enumerate(level):
            node.next = level[i + 1] if i + 1 < len(level) else None
            pairs.append((node.val, node.next.val if node.next else None))
            if node.left:
                q.append(node.left)
            if node.right:
                q.append(node.right)
    return pairs


if __name__ == '__main__':
    #         1
    #        / \
    #       2   3
    #      / \   \
    #     4   5   6
    #        /
    #       7
    root = build([1, 2, 3, 4, 5, None, 6, None, None, 7])

    print('层序        :', levels(root))
    print('右视图      :', right_side_view(root))
    print('左视图      :', left_side_view(root))
    print('锯齿序      :', zigzag(root))
    print('每层平均值  :', level_averages(root))
    print('最小深度    :', min_depth(root))
    print('最大宽度    :', width(root))
    print()

    print('next 指针 (值, 右侧值):')
    for v, nx in connect_next(root):
        print(f'  {v} -> {nx}')
    print()

    # 极端形状：一条左斜链，最小深度与最大深度都等于节点数
    chain = build([1, 2, None, 3, None, 4])
    print('左斜链层序:', levels(chain))
    print('左斜链最小深度:', min_depth(chain), '宽度:', width(chain))
    print()
    print('单节点:', levels(TreeNode(5)), right_side_view(TreeNode(5)))
