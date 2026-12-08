# 题目：defaultdict 默认值字典
# defaultdict 解决的是「先判断 key 是否存在再初始化」这个重复模式。
# 三种最常用的工厂函数：
#   list  -> 建分组、建邻接表、建倒排索引
#   int   -> 计数（等价于 Counter 的雏形）
#   set   -> 去重分组
#
# 关键区别：defaultdict 访问缺键会「自动插入」该键，
# 所以 `if k in d` 之前别用 d[k] 探测，否则字典会被悄悄撑大。

from collections import defaultdict


def group_by(items, keyfunc):
    """最经典用法：一行完成分组。"""
    out = defaultdict(list)
    for it in items:
        out[keyfunc(it)].append(it)
    return out


def build_index(docs):
    """倒排索引：词 -> 出现该词的所有文档编号。"""
    index = defaultdict(set)
    for doc_id, text in docs.items():
        for word in text.lower().split():
            index[word].add(doc_id)
    return index


def build_graph(edges):
    """邻接表：无向图要双向添加。"""
    g = defaultdict(list)
    for u, v in edges:
        g[u].append(v)
        g[v].append(u)
    return g


def tree():
    """无限嵌套的 dict（类似 JSON 的任意深度）。"""
    return defaultdict(tree)


def to_plain(d):
    """把 defaultdict 转成普通 dict（含递归转嵌套）。"""
    if isinstance(d, dict):
        return {k: to_plain(v) for k, v in d.items()}
    return d


def trap_demo():
    """陷阱：用 [] 访问不存在的键会创建它。"""
    d = defaultdict(int)
    print('  访问前:', dict(d))
    v = d['missing']              # 这一行已经把键插进去了
    print('  读了一次 d["missing"] 后:', dict(d), ' 值 =', v)
    d2 = defaultdict(int)
    print('  用 get 不插入:', d2.get('missing'), ' 字典仍是', dict(d2))
    print('  用 in 不插入  :', 'missing' in d2, ' 字典仍是', dict(d2))


if __name__ == '__main__':
    print('=== 1. 分组 ===')
    students = [
        ('张三', '一班', 88), ('李四', '二班', 92),
        ('王五', '一班', 75), ('赵六', '二班', 60),
        ('钱七', '三班', 95),
    ]
    by_cls = group_by(students, lambda s: s[1])
    for cls, members in sorted(by_cls.items()):
        scores = [m[2] for m in members]
        print(f'  {cls}: {[m[0] for m in members]} 平均 {sum(scores) / len(scores):.1f}')
    print()

    print('=== 2. 计数 ===')
    words = 'the quick brown fox jumps over the lazy dog the end'.split()
    cnt = defaultdict(int)
    for w in words:
        cnt[w] += 1                    # 不用先判断存在性
    print('  ', dict(sorted(cnt.items(), key=lambda kv: -kv[1])[:5]))
    print()

    print('=== 3. 去重分组 ===')
    pairs = [('水果', '苹果'), ('蔬菜', '白菜'), ('水果', '香蕉'),
             ('水果', '苹果'), ('蔬菜', '萝卜')]
    bag = defaultdict(set)
    for cat, item in pairs:
        bag[cat].add(item)             # set 自动去重
    print('  ', {k: sorted(v) for k, v in bag.items()})
    print()

    print('=== 4. 倒排索引 ===')
    docs = {
        1: 'python is easy',
        2: 'java is verbose',
        3: 'python and java are both popular',
    }
    idx = build_index(docs)
    for word in ('python', 'java', 'is', 'popular'):
        print(f'  {word:10} -> 文档 {sorted(idx[word])}')
    print()

    print('=== 5. 邻接表建图 ===')
    edges = [('A', 'B'), ('A', 'C'), ('B', 'D'), ('C', 'D'), ('D', 'E')]
    g = build_graph(edges)
    for node, nbrs in sorted(g.items()):
        print(f'  {node}: {sorted(nbrs)}  度={len(nbrs)}')
    print()

    print('=== 6. 无限嵌套结构 ===')
    t = tree()
    t['config']['database']['host'] = '127.0.0.1'
    t['config']['database']['port'] = 5432
    t['config']['cache']['ttl'] = 300
    print('  ', to_plain(t))
    print()

    print('=== 7. 陷阱：读操作会创建键 ===')
    trap_demo()
    print()

    print('=== 8. 聚合计算（累加列表）===')
    sales = [
        ('一月', 'A', 100), ('一月', 'B', 200),
        ('二月', 'A', 150), ('二月', 'B', 80), ('二月', 'C', 60),
    ]
    matrix = defaultdict(lambda: defaultdict(int))
    for month, product, amount in sales:
        matrix[month][product] += amount
    print(f'  {"":6}' + ''.join(f'{p:>8}' for p in ('A', 'B', 'C')))
    for month in ('一月', '二月'):
        row = ''.join(f'{matrix[month][p]:>8}' for p in ('A', 'B', 'C'))
        print(f'  {month:6}{row}')
    print('  注意：lambda 里创建 defaultdict 才能做二维，int 不行')
    print()

    print('=== 9. defaultdict vs setdefault vs get ===')
    data = {'a': [1]}
    print('  setdefault("b", []).append(2):', data['a'], data.setdefault('b', []))
    data2 = {'a': [1]}
    d3 = defaultdict(list, data2)
    d3['b'].append(3)
    print('  defaultdict 写法更短:', dict(d3))
    print()

    print('=== 10. 常见错误 ===')
    errs = defaultdict(int)
    for code in [500, 404, 500, 200]:
        errs[code] += 1
    print('  正常:', dict(errs))
    # 错误用法：把 defaultdict 当普通 dict 传给 json.dumps 是没问题的
    import json
    print('  json.dumps 可直接序列化:', json.dumps(dict(errs), ensure_ascii=False))
    print('  但如果有未访问的键，序列化结果里不会出现空值——这是好事')
