# 实例135：栈的两种实现
#
# 题目：用列表和链表分别实现栈，并用栈解决括号匹配问题。
#
# 程序分析：栈是「后进先出」（LIFO）。用 Python 列表实现最简单，「栈顶」就是列表末尾，
#           append/pop 都是 O(1)。注意不要用 pop(0)/insert(0)，那是 O(n)。

# 1) 列表实现
class ListStack:
    def __init__(self):
        self._items = []

    def push(self, item):
        self._items.append(item)

    def pop(self):
        if self.is_empty():
            raise IndexError('栈为空')
        return self._items.pop()

    def peek(self):
        if self.is_empty():
            raise IndexError('栈为空')
        return self._items[-1]

    def is_empty(self):
        return not self._items

    def __len__(self):
        return len(self._items)

    def __repr__(self):
        return f'ListStack(栈顶->{self._items[::-1]})'


s = ListStack()
for ch in 'abc':
    s.push(ch)
print(s)
print('栈顶:', s.peek())
print('弹出一个:', s.pop())
print(s, '| 长度:', len(s))


# 2) 链表实现：不受列表扩容影响，理论上是严格的 O(1)
class Node:
    __slots__ = ('value', 'next')       # 用 slots 省内存

    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class LinkedStack:
    def __init__(self):
        self._head = None
        self._size = 0

    def push(self, item):
        self._head = Node(item, self._head)      # 新节点指向原栈顶
        self._size += 1

    def pop(self):
        if self._head is None:
            raise IndexError('栈为空')
        node = self._head
        self._head = node.next
        self._size -= 1
        return node.value

    def peek(self):
        if self._head is None:
            raise IndexError('栈为空')
        return self._head.value

    def is_empty(self):
        return self._head is None

    def __len__(self):
        return self._size

    def to_list(self):
        out, cur = [], self._head
        while cur:
            out.append(cur.value)
            cur = cur.next
        return out


ls = LinkedStack()
for ch in 'xyz':
    ls.push(ch)
print('\n链表栈:', ls.to_list(), '| 栈顶:', ls.peek())
print('全部弹出:', [ls.pop() for _ in range(3)], '| 空:', ls.is_empty())

# 3) 经典应用：括号匹配
def is_balanced(text):
    pairs = {')': '(', ']': '[', '}': '{'}
    stack = []
    for i, ch in enumerate(text):
        if ch in '([{':
            stack.append((ch, i))
        elif ch in pairs:
            if not stack:
                return False, f'位置 {i} 的 {ch!r} 没有对应的左括号'
            left, pos = stack.pop()
            if left != pairs[ch]:
                return False, f'位置 {i} 的 {ch!r} 与位置 {pos} 的 {left!r} 不匹配'
    if stack:
        ch, pos = stack[-1]
        return False, f'位置 {pos} 的 {ch!r} 没有闭合'
    return True, '全部匹配'


for expr in ('(a[b]{c})', '([]{)}', '((()))', '(()', ')('):
    ok, msg = is_balanced(expr)
    print(f'{expr:<12} {"通过" if ok else "失败"}: {msg}')

# 4) 用栈实现撤销功能
class TextEditor:
    def __init__(self):
        self.text = ''
        self.history = ListStack()

    def type(self, s):
        self.history.push(self.text)      # 记录修改前的状态
        self.text += s

    def undo(self):
        if self.history.is_empty():
            return '没有可撤销的操作'
        self.text = self.history.pop()
        return f'撤销后: {self.text!r}'


ed = TextEditor()
ed.type('你好')
ed.type('，世界')
print('\n编辑器:', ed.text)
print(ed.undo())
print(ed.undo())
print(ed.undo())
