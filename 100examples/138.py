# 题目：链表——反转与合并
# 单链表只记得下一个节点，所以「反转」必须边走边改指针，
# 关键是先把 next 存好，再回头改，否则链会断掉。


class Node:
    __slots__ = ('val', 'next')

    def __init__(self, val, nxt=None):
        self.val = val
        self.next = nxt

    def __repr__(self):
        return f'Node({self.val})'


def build(values):
    head = None
    for v in reversed(values):      # 倒着接，顺序才对
        head = Node(v, head)
    return head


def to_list(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


def reverse_iter(head):
    """迭代法：三指针滚动，空间 O(1)。"""
    prev = None
    cur = head
    while cur:
        nxt = cur.next     # 1. 先记住后面
        cur.next = prev    # 2. 掉头
        prev = cur         # 3. 两个指针一起前移
        cur = nxt
    return prev


def reverse_rec(head):
    """递归法：先反转后面的部分，再把自己接在尾巴上。"""
    if head is None or head.next is None:
        return head
    new_head = reverse_rec(head.next)
    head.next.next = head     # 后一个节点指回来
    head.next = None          # 自己变成新尾巴
    return new_head


def reverse_range(head, m, n):
    """只反转第 m 到第 n 个节点（1 起算），用哑节点省掉边界特判。"""
    dummy = Node(0, head)
    pre = dummy
    for _ in range(m - 1):
        pre = pre.next
    cur = pre.next
    for _ in range(n - m):
        nxt = cur.next
        cur.next = nxt.next
        nxt.next = pre.next
        pre.next = nxt
    return dummy.next


def merge_sorted(a, b):
    dummy = Node(0)
    tail = dummy
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b      # 剩下那截直接接上
    return dummy.next


def middle(head):
    """快慢指针找中点，偶数个时返回前一个。"""
    slow = fast = head
    while fast.next and fast.next.next:
        slow = slow.next
        fast = fast.next.next
    return slow


def has_cycle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False


if __name__ == '__main__':
    head = build([1, 2, 3, 4, 5])
    print('原链表      :', to_list(head))
    print('迭代反转    :', to_list(reverse_iter(build([1, 2, 3, 4, 5]))))
    print('递归反转    :', to_list(reverse_rec(build([1, 2, 3, 4, 5]))))
    print()

    # 反转两次应还原，验证两条路径互为逆操作
    twice = reverse_rec(reverse_iter(build([1, 2, 3, 4, 5])))
    print('转两次还原  :', to_list(twice))
    print()

    head = build(list(range(1, 8)))
    print('原链表      :', to_list(head))
    print('反转 2~5    :', to_list(reverse_range(head, 2, 5)))
    print('反转 1~1    :', to_list(reverse_range(build([1, 2, 3]), 1, 1)))
    print('反转 1~3    :', to_list(reverse_range(build([1, 2, 3]), 1, 3)))
    print()

    a = build([1, 3, 5, 7])
    b = build([2, 3, 6])
    print('合并 [1,3,5,7] 与 [2,3,6]:', to_list(merge_sorted(a, b)))
    print()

    print('5 个节点的中点:', middle(build([1, 2, 3, 4, 5])).val)
    print('4 个节点的中点:', middle(build([1, 2, 3, 4])).val)
    print()

    loop = build([1, 2, 3, 4])
    tail = loop
    while tail.next:
        tail = tail.next
    tail.next = loop.next          # 制造环 2 -> 3 -> 4 -> 2
    print('有环链表检测:', has_cycle(loop))
    print('无环链表检测:', has_cycle(build([1, 2, 3])))
