# 题目：最短路径——Dijkstra 与 Bellman-Ford
# Dijkstra：边权非负时的最短路径，贪心地每次取出距离最小的未定节点。
#   用 heapq 实现 O((V+E) log V)。
# Bellman-Ford：可以有负权边，松弛 V-1 轮；再跑一轮若还能松弛，说明存在负环。

import heapq
from collections import defaultdict


def dijkstra(graph, start):
    """graph: {u: [(v, w), ...]}。返回 (距离表, 前驱表)。"""
    dist = {start: 0}
    parent = {start: None}
    # 堆里存 (距离, 节点)。旧条目可能重复，出堆时用距离比对过滤
    pq = [(0, start)]
    done = set()

    while pq:
        d, u = heapq.heappop(pq)
        if u in done:               # 这条是过期记录，跳过
            continue
        done.add(u)
        for v, w in graph.get(u, []):
            if w < 0:
                raise ValueError('Dijkstra 不支持负权边，请改用 Bellman-Ford')
            nd = d + w
            if nd < dist.get(v, float('inf')):
                dist[v] = nd
                parent[v] = u
                heapq.heappush(pq, (nd, v))
    return dist, parent


def path_of(parent, end):
    if end not in parent:
        return None
    out, cur = [], end
    while cur is not None:
        out.append(cur)
        cur = parent[cur]
    return out[::-1]


def bellman_ford(graph, n_nodes, start):
    """返回 (距离表, 前驱表, 是否有负环)。"""
    INF = float('inf')
    dist = {i: INF for i in range(n_nodes)}
    dist[start] = 0
    parent = {start: None}

    for _ in range(n_nodes - 1):
        updated = False
        for u in graph:
            if dist[u] == INF:
                continue
            for v, w in graph[u]:
                if dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w
                    parent[v] = u
                    updated = True
        if not updated:              # 提前收敛
            break

    # 第 V 轮还能松弛 -> 负环
    for u in graph:
        if dist[u] == INF:
            continue
        for v, w in graph[u]:
            if dist[u] + w < dist[v]:
                return dist, parent, True
    return dist, parent, False


def floyd_warshall(n, edges):
    """多源最短路：三重循环，O(n^3)，但代码最短且能处理负权（无负环时）。"""
    INF = float('inf')
    d = [[INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)

    for k in range(n):
        for i in range(n):
            if d[i][k] == INF:
                continue
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d


if __name__ == '__main__':
    # 经典示例（来自算法教材）
    #   0 -4- 1 -1- 2
    #   |     |     |
    #   2     5     3
    #   |     |     |
    #   3 -1- 4 -2- 5
    graph = {
        0: [(1, 4), (3, 2)],
        1: [(2, 1), (4, 5)],
        2: [(5, 3)],
        3: [(4, 1)],
        4: [(5, 2)],
        5: [],
    }
    print('=== Dijkstra（非负权）===')
    dist, parent = dijkstra(graph, 0)
    for v in sorted(dist):
        print(f'  0 -> {v}: 距离 {dist[v]}，路径 {path_of(parent, v)}')
    print()

    print('=== Floyd-Warshall 全源最短路 ===')
    edges = [(u, v, w) for u in graph for v, w in graph[u]]
    d = floyd_warshall(6, edges)
    print('     ' + ''.join(f'{j:>5}' for j in range(6)))
    for i in range(6):
        row = ''.join('  inf' if d[i][j] == float('inf') else f'{d[i][j]:>5}' for j in range(6))
        print(f'  {i}  {row}')
    print('  与 Dijkstra 结果一致:',
          all(d[0][v] == dist[v] for v in range(6)))
    print()

    print('=== 负权边：Dijkstra 会出错，Bellman-Ford 正确 ===')
    neg = {
        0: [(1, 4), (2, 5)],
        1: [(2, -3)],
        2: [],
    }
    try:
        dijkstra(neg, 0)
    except ValueError as e:
        print('  Dijkstra:', e)
    d_bf, p_bf, neg_cycle = bellman_ford(neg, 3, 0)
    print('  Bellman-Ford 距离:', d_bf, ' 有负环:', neg_cycle)
    print('  0->2 路径:', path_of(p_bf, 2), '（走 0->1->2 只需 4 + (-3) = 1）')
    print()

    print('=== 负环检测 ===')
    neg_cycle_graph = {
        0: [(1, 1)],
        1: [(2, -1)],
        2: [(1, -1)],       # 1 <-> 2 构成负环，总和 -2
    }
    _, _, has_neg = bellman_ford(neg_cycle_graph, 3, 0)
    print('  图 0->1(+1), 1->2(-1), 2->1(-1) 有负环:', has_neg)
    print()

    print('=== 不可达节点 ===')
    g2 = {0: [(1, 1)], 1: [], 2: [(0, 1)]}
    dist2, _ = dijkstra(g2, 0)
    print('  0 可达:', dist2, ' （节点 2 不可达，不出现在距离表里）')
