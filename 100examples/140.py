# 题目：二叉树的四种遍历
# 前序（根左右）、中序（左根右）、后序（左右根）是深度优先；
# 层序是广度优先，要用队列。
# 递归版直观，迭代版能避免深树爆栈，两个都写一遍对照。


class TreeNode:
    __slots__ = ('val', 'left', 'right')

    def __init__(self, val, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

    def __repr__(self):
        return f'TreeNode({self.val})'


def build_tree(values):
    """按层序（含 None 占位）建树，方便手写测试用例。"""
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue = [root]
    i = 1
    while queue and i < len(values):
        node = queue.pop(0)
        if i < len(values) and values[i] is not None:
            node.left = TreeNode(values[i])
            queue.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i])
            queue.append(node.right)
        i += 1
    return root


# ---------- 递归版 ----------

def preorder_rec(node, out=None):
    out = [] if out is None else out
    if node:
        out.append(node.val)
        preorder_rec(node.left, out)
        preorder_rec(node.right, out)
    return out


def inorder_rec(node, out=None):
    out = [] if out is None else out
    if node:
        inorder_rec(node.left, out)
        out.append(node.val)
        inorder_rec(node.right, out)
    return out


def postorder_rec(node, out=None):
    out = [] if out is None else out
    if node:
        postorder_rec(node.left, out)
        postorder_rec(node.right, out)
        out.append(node.val)
    return out


# ---------- 迭代版 ----------

def preorder_iter(root):
    res, stack = [], [root] if root else []
    while stack:
        node = stack.pop()
        res.append(node.val)
        # 栈是后进先出，先压右再压左，才能先访问左
        if node.right:
            stack.append(node.right)
        if node.left:
            stack.append(node.left)
    return res


def inorder_iter(root):
    res, stack, cur = [], [], root
    while cur or stack:
        while cur:              # 一路向左，把沿途节点压栈
            stack.append(cur)
            cur = cur.left
        cur = stack.pop()       # 弹出即访问
        res.append(cur.val)
        cur = cur.right         # 转向右子树
    return res


def postorder_iter(root):
    """后序 = 根右左的逆序。先按「根右左」走一遍再整体翻转。"""
    if not root:
        return []
    res, stack = [], [root]
    while stack:
        node = stack.pop()
        res.append(node.val)
        if node.left:
            stack.append(node.left)
        if node.right:
            stack.append(node.right)
    return res[::-1]


def level_order(root):
    """层序：结果按层分组，方便看出每层结构。"""
    if not root:
        return []
    res, queue = [], [root]
    while queue:
        level = []
        nxt = []
        for node in queue:
            level.append(node.val)
            if node.left:
                nxt.append(node.left)
            if node.right:
                nxt.append(node.right)
        res.append(level)
        queue = nxt
    return res


def depth(root):
    if not root:
        return 0
    return 1 + max(depth(root.left), depth(root.right))


if __name__ == '__main__':
    #         1
    #        / \
    #       2   3
    #      / \   \
    #     4   5   6
    #        /
    #       7
    root = TreeNode(1,
                    TreeNode(2, TreeNode(4), TreeNode(5, TreeNode(7))),
                    TreeNode(3, None, TreeNode(6)))

    print('前序 递归:', preorder_rec(root))
    print('前序 迭代:', preorder_iter(root))
    print()
    print('中序 递归:', inorder_rec(root))
    print('中序 迭代:', inorder_iter(root))
    print()
    print('后序 递归:', postorder_rec(root))
    print('后序 迭代:', postorder_iter(root))
    print()
    print('层序分组 :', level_order(root))
    print('最大深度 :', depth(root))
    print()

    # 用 build_tree 复现同一棵树，验证写法等价
    same = build_tree([1, 2, 3, 4, 5, None, 6, None, None, 7])
    print('build_tree 前序:', preorder_iter(same))
    print('三序都一致      :',
          preorder_iter(same) == preorder_rec(root)
          and inorder_iter(same) == inorder_rec(root)
          and postorder_iter(same) == postorder_rec(root))
    print()

    print('只有根  :', level_order(TreeNode(9)))
    print('空 树   :', level_order(None), depth(None))
