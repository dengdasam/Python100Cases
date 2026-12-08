# -*- coding: utf-8 -*-
"""197. typing 进阶

知识点：
  1. TypedDict：给字典定义固定键和类型
  2. Protocol：结构化子类型（鸭子类型的静态检查）
  3. Literal：限定取值只能是几个字面量
  4. Generic / TypeVar：泛型容器
  5. Callable / ParamSpec：函数签名的类型
  6. Annotated：给类型附加元数据（校验、依赖注入）

注意：这些注解在运行时默认不校验，需要 mypy / pydantic 之类的工具。
      本示例用运行时的类型读取函数演示它们“能被程序读到”这一点。
"""

from typing import (
    TypedDict, Protocol, Literal, Generic, TypeVar, Callable,
    Annotated, Any, Optional, overload, get_type_hints, runtime_checkable,
)


# ------------------------------------------------------------ TypedDict
class Movie(TypedDict):
    title: str
    year: int
    rating: float


class MovieOptional(TypedDict, total=False):
    """total=False：所有键都可选。"""
    director: str
    duration: int


class MoviePartial(TypedDict):
    title: str


class MovieFull(MoviePartial, total=False):
    """继承 + total=False：title 必填，其余可选。"""
    year: int
    rating: float


def demo_typeddict():
    m: Movie = {'title': '让子弹飞', 'year': 2010, 'rating': 9.0}
    print('  TypedDict 实例      ', m)
    print('  本质还是 dict       ', type(m), isinstance(m, dict))
    print('  可以正常按键访问     ', m['title'], m['year'])

    print('  类型注解能被读出来：')
    hints = get_type_hints(Movie)
    for k, v in hints.items():
        print(f'    {k:<8} {v.__name__}')

    print('  total=False 全部可选：', get_type_hints(MovieOptional))
    print('  继承 + total=False  ：', list(get_type_hints(MovieFull)))

    print('  运行时不做校验（这是关键）：')
    bad: Movie = {'title': 123, 'year': 'not a year'}   # type: ignore
    print('    故意写错类型也能跑：', bad)
    print('    → 只有 mypy 这类静态检查器才会报错')

    print('  __required_keys__ / __optional_keys__（3.9+）：')
    print('    Movie  required:', Movie.__required_keys__)
    print('    MovieFull required:', MovieFull.__required_keys__,
          ' optional:', MovieFull.__optional_keys__)


# ------------------------------------------------------------- Protocol
@runtime_checkable
class Drawable(Protocol):
    """任何有 draw() 方法的对象都算 Drawable，无需继承。"""

    def draw(self) -> str: ...


class Circle:
    def draw(self) -> str:
        return '○'


class Square:
    def draw(self) -> str:
        return '□'


class NotDrawable:
    def paint(self) -> str:
        return 'x'


def render_all(items: list[Drawable]) -> list[str]:
    return [d.draw() for d in items]


def demo_protocol():
    shapes = [Circle(), Square()]
    print('  render_all        ', render_all(shapes))
    print('  没有继承关系       ', type(shapes[0]).__mro__)

    print('  runtime_checkable 让 isinstance 生效：')
    for obj in [Circle(), Square(), NotDrawable()]:
        print(f'    {type(obj).__name__:<12} isinstance Drawable '
              f'→ {isinstance(obj, Drawable)}')
    print('  注意：runtime_checkable 只检查方法名是否存在，不检查签名！')

    # Protocol 与抽象基类的区别
    print('  Protocol vs ABC：')
    print('    Protocol  结构化：实现方法即可，不需要显式继承')
    print('    ABC       名义化：必须继承并实现抽象方法')
    print('    Protocol 更适合给第三方库的类型做适配')


# --------------------------------------------------------------- Literal
Mode = Literal['r', 'w', 'a', 'x']
Level = Literal[1, 2, 3]


def open_mode(mode: Mode) -> str:
    assert mode in ('r', 'w', 'a', 'x')     # 运行时自己校验
    return f'打开模式 {mode}'


def demo_literal():
    print('  Literal 限定取值：')
    for m in ['r', 'w']:
        print('   ', open_mode(m))
    try:
        open_mode('z')    # type: ignore
    except AssertionError:
        print('    传入 "z" 触发断言 → Literal 的运行时保护要自己写')

    print('  get_args 取出所有允许值：')
    from typing import get_args, get_origin
    print('    Mode   args =', get_args(Mode))
    print('    Level  args =', get_args(Level))
    print('    Mode   origin =', get_origin(Mode))

    # Literal 常用于配合 __init__ 做参数白名单
    print('  实用：用 get_args 自动生成校验白名单')
    allowed = set(get_args(Mode))
    for v in ['r', 'z']:
        print(f'    "{v}" 合法？{v in allowed}')


# -------------------------------------------------------------- Generic
T = TypeVar('T')
K = TypeVar('K')
V = TypeVar('V')


class Stack(Generic[T]):
    """泛型栈：类型参数 T 一路传递下去。"""

    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        self._items.append(item)

    def pop(self) -> Optional[T]:
        return self._items.pop() if self._items else None

    def __len__(self) -> int:
        return len(self._items)

    def __repr__(self) -> str:
        return f'Stack({self._items})'


def first_or_none(items: list[T]) -> Optional[T]:
    return items[0] if items else None


def pairs_of(k: K, v: V) -> tuple[K, V]:
    return (k, v)


def demo_generic():
    s: Stack[int] = Stack()
    for i in [1, 2, 3]:
        s.push(i)
    print('  Stack[int]        ', s, ' len=', len(s))
    print('  pop               ', s.pop(), ' 剩余', s)

    st: Stack[str] = Stack()
    st.push('a')
    print('  Stack[str]        ', st)

    print('  first_or_none     ', first_or_none([10, 20]),
          first_or_none([]))
    print('  pairs_of          ', pairs_of('k', 1))

    print('  Stack[int] is Stack[str] ?', Stack[int] is Stack[str],
          '（两个别名对象不相等）')
    print('  但它们的 __origin__ 是同一个类：',
          Stack[int].__origin__ is Stack[str].__origin__)
    print('  → 泛型参数只在静态检查时存在，运行时被擦除（type erasure）；')
    print('    Stack[int]() 和 Stack[str]() 建出来的实例其实是同一个类')
    a = Stack[int]()
    b = Stack[str]()
    print('  实例类型相同：', type(a) is type(b), type(a).__name__)
    print('  取回类型参数 get_origin / __args__：',
          Stack[int].__origin__, Stack[int].__args__)


# -------------------------------------------------------------- Callable
def apply(fn: Callable[[int, int], int], a: int, b: int) -> int:
    return fn(a, b)


def demo_callable():
    print('  Callable[[int,int],int]')
    print('    apply(add, 2, 3)  ', apply(lambda x, y: x + y, 2, 3))
    print('    apply(max, 2, 3)  ', apply(max, 2, 3))
    print('  → 只约束“可调用 + 参数个数 + 返回类型”，不约束具体函数')

    # 回调签名更精确的写法（ParamSpec，3.10+）
    print('  ParamSpec 能保留参数名与默认值信息（3.10+）：')
    try:
        from typing import ParamSpec, Concatenate
        P = ParamSpec('P')
        R = TypeVar('R')

        def logged(fn: Callable[P, R]) -> Callable[P, R]:
            def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
                print('    [log] 调用', fn.__name__)
                return fn(*args, **kwargs)
            return wrapper

        @logged
        def add3(a: int, b: int, c: int = 0) -> int:
            return a + b + c

        print('    add3(1, 2) =', add3(1, 2))
        print('    add3(1, 2, 3) =', add3(1, 2, 3))
        print('    ParamSpec 让 wrapper 保持原函数的完整签名')
    except ImportError:
        print('    （当前 Python 版本不支持 ParamSpec）')


# ------------------------------------------------------------- Annotated
# Annotated 可以给类型挂元数据，框架据此做校验或注入
PositiveInt = Annotated[int, 'must be > 0', {'min': 1}]
ShortStr = Annotated[str, 'length <= 5']


def create_user(name: ShortStr, age: PositiveInt) -> dict:
    return {'name': name, 'age': age}


def validate_annotated(fn, kwargs) -> list[str]:
    """用 Annotated 的元数据自己做一次运行时校验。"""
    hints = get_type_hints(fn, include_extras=True)
    errors = []
    for key, hint in hints.items():
        if key == 'return':
            continue
        base = hint.__origin__ if hasattr(hint, '__origin__') else hint
        meta = hint.__metadata__ if hasattr(hint, '__metadata__') else ()
        val = kwargs.get(key)
        for m in meta:
            if m == 'must be > 0' and not (isinstance(val, int) and val > 0):
                errors.append(f'{key}: 必须为正整数，实际 {val!r}')
            elif m == 'length <= 5' and not (isinstance(val, str) and len(val) <= 5):
                errors.append(f'{key}: 长度不能超过 5，实际 {val!r}')
    return errors


def demo_annotated():
    print('  Annotated[int, "must be > 0"]')
    print('    create_user("张三", 28) =', create_user('张三', 28))

    print('  读取元数据：')
    hints = get_type_hints(create_user, include_extras=True)
    for k, v in hints.items():
        if hasattr(v, '__metadata__'):
            print(f'    {k:<8} 基础类型 {v.__origin__.__name__:<5} '
                  f'元数据 {v.__metadata__}')

    print('  自己做运行时校验：')
    cases = [
        ({'name': '张三', 'age': 28}, '正常'),
        ({'name': '张三', 'age': -1}, '负数年龄'),
        ({'name': '这是个很长的名字', 'age': 20}, '名字过长'),
        ({'name': '李四', 'age': 'x'}, '年龄非数字'),
    ]
    for kw, desc in cases:
        errs = validate_annotated(create_user, kw)
        status = '✓ 通过' if not errs else '✗ ' + '; '.join(errs)
        print(f'    {desc:<10} {status}')

    print('  → 这就是 pydantic / FastAPI 参数校验的核心思路')


# ------------------------------------------------------------- overload
@overload
def parse(x: int) -> int: ...
@overload
def parse(x: str) -> int: ...
@overload
def parse(x: None) -> None: ...


def parse(x):
    """@overload 只是给静态检查器看的，真正的实现只有一个。"""
    if x is None:
        return None
    return int(x)


def demo_overload():
    print('  @overload 声明多种签名，运行时只有最后一个实现生效')
    print('    parse(42)    =', parse(42))
    print('    parse("42")  =', parse('42'))
    print('    parse(None)  =', parse(None))
    print('    → 好处：调用处能获得精确的返回类型推断')
    print('      例如 parse(None) 的返回类型是 None，不是 int | None')


# --------------------------------------------------------------- 综合
def demo_summary():
    from typing import get_args, get_origin

    print('  几个 introspection 工具：')
    samples = [
        ('list[int]', list[int]),
        ('dict[str, int]', dict[str, int]),
        ('Optional[int]', Optional[int]),
        ('Literal["a","b"]', Literal['a', 'b']),
        ('Callable[[int], str]', Callable[[int], str]),
    ]
    for label, tp in samples:
        origin = get_origin(tp)
        args = get_args(tp)
        print(f'    {label:<22} origin={str(origin):<20} args={args}')

    print('  PEP 604 的 X | Y（3.10+）与 Optional[X] 等价：')
    print('    int | None          =', int | None)
    print('    Optional[int]       =', Optional[int])
    print('    两者相等？           ', (int | None) == Optional[int])

    print('  内置泛型（3.9+）替代 typing.List/Dict：')
    print('    ✅ list[int] / dict[str, int] / tuple[int, ...]')
    print('    ⚠️ typing.List[int] 仍可用，但已不推荐用于新代码')


def main():
    print('=== 1. TypedDict 字典类型 ===')
    demo_typeddict()
    print('=== 2. Protocol 结构化子类型 ===')
    demo_protocol()
    print('=== 3. Literal 限定取值 ===')
    demo_literal()
    print('=== 4. Generic 泛型 ===')
    demo_generic()
    print('=== 5. Callable 与 ParamSpec ===')
    demo_callable()
    print('=== 6. Annotated 附加元数据 ===')
    demo_annotated()
    print('=== 7. overload 重载声明 ===')
    demo_overload()
    print('=== 8. introspection 工具汇总 ===')
    demo_summary()


if __name__ == '__main__':
    main()
