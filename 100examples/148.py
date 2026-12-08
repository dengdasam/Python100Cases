# 题目：并查集（Union-Find）
# 并查集解决的是「动态连通性」问题：不断合并集合，随时回答两个元素是否同属一个集合。
# 两个关键优化缺一不可：
#   1. 路径压缩：查找时把沿途节点直接挂到根上
#   2. 按秩合并（或按大小合并）：矮树挂到高树下，避免退化成链
# 两者结合后，单次操作的均摊复杂度接近常数 alpha(n)。


class UnionFind:
    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n        # 每棵树的节点数
        self.count = n             # 连通分量个数
        self.ops = 0               # 统计 find 里的循环次数，用来观察优化效果

    def find(self, x):
        # 迭代版路径压缩，避免深树上递归栈溢出
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:      # 第二遍：把沿途节点全指向根
            self.parent[x], x = root, self.parent[x]
            self.ops += 1
        self.ops += 1
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                   # 本来就连着，合并不产生变化
        if self.size[ra] < self.size[rb]:  # 小的挂到大的下面
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.count -= 1
        return True

    def connected(self, a, b):
        return self.find(a) == self.find(b)

    def groups(self):
        """把同一集合的元素分到一起，方便观察。"""
        out = {}
        for i in range(len(self.parent)):
            out.setdefault(self.find(i), []).append(i)
        return list(out.values())

    def component_size(self, x):
        return self.size[self.find(x)]


class NaiveUnionFind:
    """对照组：没有路径压缩、没有按大小合并，会退化成链表。"""

    def __init__(self, n):
        self.parent = list(range(n))
        self.ops = 0

    def find(self, x):
        while self.parent[x] != x:
            x = self.parent[x]
            self.ops += 1
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        self.parent[ra] = rb          # 无条件挂上去
        return True


def kruskal(n, edges):
    """最小生成树：按边权排序，能合并就选这条边。"""
    uf = UnionFind(n)
    total = 0
    picked = []
    for w, u, v in sorted(edges):
        if uf.union(u, v):
            picked.append((u, v, w))
            total += w
            if len(picked) == n - 1:
                break
    return total, picked


def count_islands(grid):
    """岛屿数量：把相邻的陆地用并查集连起来，数连通分量即可。"""
    if not grid or not grid[0]:
        return 0
    rows, cols = len(grid), len(grid[0])
    water = sum(row.count('0') for row in grid)
    uf = UnionFind(rows * cols)
    uf.count = rows * cols - water          # 只有陆地才计数
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == '0':
                continue
            for dr, dc in ((0, 1), (1, 0)):     # 只看右和下，避免重复
                nr, nc = r + dr, c + dc
                if nr < rows and nc < cols and grid[nr][nc] == '1':
                    uf.union(r * cols + c, nr * cols + nc)
    return uf.count


if __name__ == '__main__':
    print('=== 基础操作 ===')
    uf = UnionFind(10)
    for a, b in [(0, 1), (1, 2), (3, 4), (5, 6), (6, 7), (7, 8)]:
        uf.union(a, b)
    print('  合并 (0,1) (1,2) (3,4) (5,6) (6,7) (7,8)')
    print('  分组:', uf.groups())
    print('  连通分量数:', uf.count)
    print('  0 和 2 连通:', uf.connected(0, 2))
    print('  0 和 3 连通:', uf.connected(0, 3))
    print('  9 所在集合大小:', uf.component_size(9))
    print('  重复合并 (0,2):', uf.union(0, 2), '(已在同一集合，返回 False)')
    print()

    print('=== 最小生成树（Kruskal）===')
    # 顶点 0~5
    edges = [(1, 0, 1), (2, 0, 2), (3, 1, 2), (4, 1, 3), (5, 2, 3),
             (6, 3, 4), (7, 4, 5), (8, 2, 4)]
    total, picked = kruskal(6, edges)
    print('  边集:', sorted(edges))
    print('  选中的边:', picked)
    print('  最小生成树总权重:', total)
    print('  顶点数 6，边数应为 5:', len(picked) == 5)
    print()

    print('=== 岛屿数量 ===')
    grid = [
        '11000',
        '11000',
        '00100',
        '00011',
    ]
    for row in grid:
        print('  ' + row)
    print('  岛屿数:', count_islands(grid))
    print()

    grid2 = ['11110', '11010', '11000', '00000']
    print('  第二个测试网格岛屿数:', count_islands(grid2))
    print('  全水:', count_islands(['000', '000']))
    print('  全陆:', count_islands(['11', '11']))
    print()

    print('=== 优化效果对比（n=3000）===')
    # 场景：反复查最底层的叶子节点，路径压缩的收益才能体现出来。
    n = 3000
    good = UnionFind(n)
    bad = NaiveUnionFind(n)
    for i in range(n - 1):
        good.union(i, i + 1)
        bad.union(i, i + 1)
    # 模拟反复查询同一个深层节点
    for _ in range(100):
        good.find(0)
        bad.find(0)
    print('  查询 100 次最深层节点，find 内部循环总次数:')
    print('    路径压缩 + 按大小合并:', good.ops)
    print('    朴素实现              :', bad.ops)
    print(f'    提速约 {bad.ops / max(good.ops, 1):.1f} 倍')
    print()

    # 更有代表性的场景：随机合并 + 随机查询
    import random
    random.seed(7)
    pairs = [(random.randrange(n), random.randrange(n)) for _ in range(3000)]
    good2, bad2 = UnionFind(n), NaiveUnionFind(n)
    for a, b in pairs:
        good2.union(a, b)
        bad2.union(a, b)
    for a, b in pairs:
        assert good2.connected(a, b) == (bad2.find(a) == bad2.find(b))
    good2.ops = bad2.ops = 0
    for a, b in pairs:
        good2.find(a)
        bad2.find(a)
    print('  随机 3000 次合并后，再查 3000 次:')
    print('    优化版循环次数:', good2.ops, ' 朴素版循环次数:', bad2.ops)
    print('    连通分量数一致:', good2.count == len({bad2.find(i) for i in range(n)}))
