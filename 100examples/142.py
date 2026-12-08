# 题目：二叉搜索树（BST）
# 左子树全部小于根、右子树全部大于根 —— 这条约束让查找变成二分。
# 关键推论：BST 的中序遍历一定是升序，反过来说，
# 拿到一个有序数组就能直接建出一棵平衡的 BST。


class BST:
    def __init__(self):
        self.root = None
        self.size = 0

    # ---------- 增 ----------
    def insert(self, val):
        if self.root is None:
            self.root = _Node(val)
        else:
            cur = self.root
            while True:
                if val < cur.val:
                    if cur.left is None:
                        cur.left = _Node(val)
                        break
                    cur = cur.left
                elif val > cur.val:
                    if cur.right is None:
                        cur.right = _Node(val)
                        break
                    cur = cur.right
                else:
                    return False      # 已存在，不重复插入
        self.size += 1
        return True

    # ---------- 查 ----------
    def contains(self, val):
        cur = self.root
        while cur:
            if val == cur.val:
                return True
            cur = cur.left if val < cur.val else cur.right
        return False

    def min_node(self, node=None):
        cur = node or self.root
        if cur is None:
            return None
        while cur.left:
            cur = cur.left
        return cur

    def max_node(self, node=None):
        cur = node or self.root
        if cur is None:
            return None
        while cur.right:
            cur = cur.right
        return cur

    def floor(self, val):
        """小于等于 val 的最大值（前驱）。"""
        cur, best = self.root, None
        while cur:
            if cur.val == val:
                return cur.val
            if cur.val < val:
                best = cur.val
                cur = cur.right
            else:
                cur = cur.left
        return best

    def ceiling(self, val):
        """大于等于 val 的最小值（后继）。"""
        cur, best = self.root, None
        while cur:
            if cur.val == val:
                return cur.val
            if cur.val > val:
                best = cur.val
                cur = cur.left
            else:
                cur = cur.right
        return best

    # ---------- 删 ----------
    def delete(self, val):
        self.root, removed = self._delete(self.root, val)
        if removed:
            self.size -= 1
        return removed

    def _delete(self, node, val):
        """返回 (新子树根, 是否删掉了)。三种情况：叶子、单子、双子。"""
        if node is None:
            return None, False
        if val < node.val:
            node.left, ok = self._delete(node.left, val)
            return node, ok
        if val > node.val:
            node.right, ok = self._delete(node.right, val)
            return node, ok
        # 找到了
        if node.left is None:
            return node.right, True
        if node.right is None:
            return node.left, True
        # 双子：用右子树的最小节点（中序后继）顶替，再删掉那个后继
        succ = self.min_node(node.right)
        node.val = succ.val
        node.right, _ = self._delete(node.right, succ.val)
        return node, True

    # ---------- 遍历 / 信息 ----------
    def inorder(self):
        out, stack, cur = [], [], self.root
        while cur or stack:
            while cur:
                stack.append(cur)
                cur = cur.left
            cur = stack.pop()
            out.append(cur.val)
            cur = cur.right
        return out

    def height(self):
        def h(n):
            return 0 if n is None else 1 + max(h(n.left), h(n.right))
        return h(self.root)

    def is_valid(self):
        """不能只比较父子，必须带上上下界。"""
        def check(n, lo, hi):
            if n is None:
                return True
            if lo is not None and n.val <= lo:
                return False
            if hi is not None and n.val >= hi:
                return False
            return check(n.left, lo, n.val) and check(n.right, n.val, hi)
        return check(self.root, None, None)

    def kth_smallest(self, k):
        stack, cur = [], self.root
        while cur or stack:
            while cur:
                stack.append(cur)
                cur = cur.left
            cur = stack.pop()
            k -= 1
            if k == 0:
                return cur.val
            cur = cur.right
        return None


class _Node:
    __slots__ = ('val', 'left', 'right')

    def __init__(self, val):
        self.val = val
        self.left = None
        self.right = None


def build_balanced(sorted_values):
    """有序数组建平衡 BST：每次取中点当根。"""
    def build(lo, hi):
        if lo > hi:
            return None
        mid = (lo + hi) // 2
        n = _Node(sorted_values[mid])
        n.left = build(lo, mid - 1)
        n.right = build(mid + 1, hi)
        return n
    t = BST()
    t.root = build(0, len(sorted_values) - 1)
    t.size = len(sorted_values)
    return t


def _height(n):
    return 0 if n is None else 1 + max(_height(n.left), _height(n.right))


def level_order(root):
    if root is None:
        return []
    res, q = [], [root]
    while q:
        res.append([n.val for n in q])
        q = [c for n in q for c in (n.left, n.right) if c]
    return res


if __name__ == '__main__':
    tree = BST()
    for v in [50, 30, 70, 20, 40, 60, 80, 35, 45, 65]:
        tree.insert(v)
    print('插入序列: [50, 30, 70, 20, 40, 60, 80, 35, 45, 65]')
    print('中序遍历:', tree.inorder(), '(升序即说明 BST 成立)')
    print('层序    :', level_order(tree.root))
    print('节点数  :', tree.size, ' 高度:', tree.height())
    print('是合法 BST:', tree.is_valid())
    print()

    print('查找 45:', tree.contains(45), ' 查找 99:', tree.contains(99))
    print('最小值:', tree.min_node().val, ' 最大值:', tree.max_node().val)
    print('floor(43):', tree.floor(43), ' ceiling(43):', tree.ceiling(43))
    print('floor(20) :', tree.floor(20), ' ceiling(80) :', tree.ceiling(80))
    print('floor(10) :', tree.floor(10), ' ceiling(90) :', tree.ceiling(90))
    print()

    for k in (1, 3, 5, 10):
        print(f'第 {k} 小: {tree.kth_smallest(k)}')
    print()

    print('删除 20 (叶子) ->', tree.delete(20), tree.inorder())
    print('删除 30 (双子) ->', tree.delete(30), tree.inorder())
    print('删除 999       ->', tree.delete(999), '节点数:', tree.size)
    print()

    bal = build_balanced(list(range(1, 16)))
    print('有序 1~15 建平衡树高度:', _height(bal.root), '（log2 16 = 4）')
    print('退化对比：顺序插入 1~15 高度:', end=' ')
    skew = BST()
    for v in range(1, 16):
        skew.insert(v)
    print(skew.height())
    print()

    print('三数顺序插入再验证合法性:', skew.is_valid(), skew.inorder() == list(range(1, 16)))
