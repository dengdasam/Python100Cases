# 题目：图的表示与遍历
# 邻接表是稀疏图的首选（空间 O(V+E)），邻接矩阵适合稠密图（查边 O(1)）。
# BFS 用队列，能求最短路径（无权图）；DFS 用栈/递归，适合连通性与拓扑排序。

from collections import deque


class Graph:
    def __init__(self, directed=False):
        self.adj = {}
        self.directed = directed

    def add_vertex(self, v):
        self.adj.setdefault(v, [])

    def add_edge(self, u, v, w=1):
        self.add_vertex(u)
        self.add_vertex(v)
        self.adj[u].append((v, w))
        if not self.directed:
            self.adj[v].append((u, w))

    def vertices(self):
        return list(self.adj)

    def neighbors(self, v):
        return self.adj.get(v, [])

    # ---------- BFS ----------
    def bfs(self, start):
        """返回访问顺序和每个点到起点的无权距离。"""
        order = []
        dist = {start: 0}
        parent = {start: None}
        q = deque([start])
        while q:
            u = q.popleft()
            order.append(u)
            for v, _ in self.adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    parent[v] = u
                    q.append(v)
        return order, dist, parent

    def shortest_path(self, start, end):
        """BFS 求无权图最短路径，回溯 parent 链。"""
        if start not in self.adj or end not in self.adj:
            return None
        _, dist, parent = self.bfs(start)
        if end not in dist:
            return None                    # 不可达
        path, cur = [], end
        while cur is not None:
            path.append(cur)
            cur = parent[cur]
        return path[::-1]

    # ---------- DFS ----------
    def dfs_recursive(self, start, visited=None, order=None):
        if visited is None:
            visited, order = set(), []
        visited.add(start)
        order.append(start)
        for v, _ in self.adj[start]:
            if v not in visited:
                self.dfs_recursive(v, visited, order)
        return order

    def dfs_iterative(self, start):
        visited, order = set(), []
        stack = [start]
        while stack:
            u = stack.pop()
            if u in visited:
                continue
            visited.add(u)
            order.append(u)
            # 逆序压栈，让出栈顺序与递归版一致
            for v, _ in reversed(self.adj[u]):
                if v not in visited:
                    stack.append(v)
        return order

    def components(self):
        """连通分量（无向图）。"""
        seen = set()
        comps = []
        for v in self.adj:
            if v not in seen:
                comp = self.dfs_recursive(v, seen, [])
                comps.append(sorted(comp))
        return comps

    def has_cycle(self):
        """判环。无向图和有向图的算法不同，靠 self.directed 分派：
        - 无向图：DFS 遇到「已访问且不是父节点」的邻居即有环
        - 有向图：三色标记，遇到灰色（还在当前递归栈上）的节点即有环
        """
        return self._cycle_directed() if self.directed else self._cycle_undirected()

    def _cycle_undirected(self):
        seen = set()

        def dfs(u, parent):
            seen.add(u)
            for v, _ in self.adj[u]:
                if v not in seen:
                    if dfs(v, u):
                        return True
                elif v != parent:
                    return True
            return False

        for v in self.adj:
            if v not in seen and dfs(v, None):
                return True
        return False

    def _cycle_directed(self):
        WHITE, GRAY, BLACK = 0, 1, 2
        color = {v: WHITE for v in self.adj}

        def dfs(u):
            color[u] = GRAY
            for v, _ in self.adj[u]:
                if color.get(v, WHITE) == GRAY:      # 回到栈上的点，形成环
                    return True
                if color.get(v, WHITE) == WHITE and dfs(v):
                    return True
            color[u] = BLACK                          # 子树处理完，出栈
            return False

        return any(color[v] == WHITE and dfs(v) for v in list(self.adj))

    def topo_sort(self):
        """拓扑排序（有向无环图）：不断取出入度为 0 的点。"""
        indeg = {v: 0 for v in self.adj}
        for u in self.adj:
            for v, _ in self.adj[u]:
                indeg[v] = indeg.get(v, 0) + 1
        q = deque([v for v, d in indeg.items() if d == 0])
        order = []
        while q:
            u = q.popleft()
            order.append(u)
            for v, _ in self.adj[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        return order if len(order) == len(indeg) else None     # None 表示有环


def to_matrix(g):
    vs = sorted(g.vertices())
    idx = {v: i for i, v in enumerate(vs)}
    n = len(vs)
    m = [[0] * n for _ in range(n)]
    for u in g.adj:
        for v, w in g.adj[u]:
            m[idx[u]][idx[v]] = w
    return vs, m


if __name__ == '__main__':
    g = Graph()
    for u, v in [('A', 'B'), ('A', 'C'), ('B', 'D'), ('C', 'D'),
                 ('D', 'E'), ('E', 'F')]:
        g.add_edge(u, v)

    print('=== 无向图 ===')
    print('  边: A-B A-C B-D C-D D-E E-F')
    order, dist, _ = g.bfs('A')
    print('  BFS 顺序:', order)
    print('  到各点距离:', dict(sorted(dist.items())))
    print('  DFS 递归 :', g.dfs_recursive('A'))
    print('  DFS 迭代 :', g.dfs_iterative('A'))
    print('  最短路径 A->F:', g.shortest_path('A', 'F'))
    print('  最短路径 A->D:', g.shortest_path('A', 'D'), '(两条等长，BFS 取先到的那条)')
    print('  连通分量:', g.components())
    print('  有无环:', g.has_cycle())
    print()

    vs, m = to_matrix(g)
    print('  邻接矩阵:')
    print('      ' + ' '.join(f'{v:>2}' for v in vs))
    for v, row in zip(vs, m):
        print(f'   {v}  ' + ' '.join(f'{x:>2}' for x in row))
    print()

    print('=== 有向无环图 + 拓扑排序 ===')
    dag = Graph(directed=True)
    for u, v in [('课1', '课2'), ('课1', '课3'), ('课2', '课4'),
                 ('课3', '课4'), ('课4', '课5')]:
        dag.add_edge(u, v)
    print('  依赖: 课1->课2, 课1->课3, 课2->课4, 课3->课4, 课4->课5')
    print('  拓扑序:', dag.topo_sort())
    print('  判环:', dag.has_cycle(), '(无环，三色标记法正确返回 False)')
    print()

    cyc = Graph(directed=True)
    for u, v in [('X', 'Y'), ('Y', 'Z'), ('Z', 'X')]:
        cyc.add_edge(u, v)
    print('  有环图 X->Y->Z->X 判环:', cyc.has_cycle())
    print('  有环图 拓扑排序结果:', cyc.topo_sort(), '(None 表示无法排序，即有环)')
    print()

    print('=== 不连通图 ===')
    d = Graph()
    d.add_edge(1, 2)
    d.add_edge(3, 4)
    d.add_vertex(5)
    print('  分量:', d.components())
    print('  1 到 3 的路径:', d.shortest_path(1, 3))
