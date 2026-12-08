# -*- coding: utf-8 -*-
"""101~200 题目清单。格式：(编号, 题目名, 一句话知识点)。
按四大主题分组，每组 25 题。
"""

MODERN = [  # 现代 Python 特性 (Python 3.7+ ~ 3.12)
    ('101', 'f-string 格式化大全', '对齐/填充/千分位/百分比/嵌套表达式'),
    ('102', '海象运算符', ':= 在 while 与推导式中的用法'),
    ('103', '位置参数与关键字参数', '仅位置 / 仅关键字 / 全部收集'),
    ('104', '解包进阶', '星号解包、嵌套解包、函数返回多值'),
    ('105', '类型注解基础', 'list[int]、Optional、Union 与 typing'),
    ('106', 'dataclass 数据类', '自动生成 __init__/__repr__/__eq__'),
    ('107', 'dataclass 排序与不可变', 'order=True、frozen=True、field 默认值'),
    ('108', 'Enum 枚举', '枚举成员、值、自动编号'),
    ('109', 'match 模式匹配', '结构化匹配与守卫条件'),
    ('110', 'match 解构', '匹配列表/字典/类实例结构'),
    ('111', '推导式进阶', '嵌套推导、条件过滤、字典与集合推导'),
    ('112', '生成器表达式与 yield', '惰性求值、内存对比、send 传值'),
    ('113', '生成器流水线', '多个生成器串联处理大文件'),
    ('114', '装饰器基础', '函数装饰器、保留元信息'),
    ('115', '带参数的装饰器', '三层嵌套、装饰器工厂'),
    ('116', 'functools.lru_cache', '缓存加速递归、maxsize 与 cache_info'),
    ('117', 'functools.partial', '固定部分参数、与 map 配合'),
    ('118', '上下文管理器 with', '__enter__/__exit__ 自定义'),
    ('119', 'contextlib 简化写法', '@contextmanager、suppress、closing'),
    ('120', '异常处理进阶', 'else/finally、自定义异常、异常链 raise from'),
    ('121', 'assert 与 __debug__', '断言用途、被 -O 优化掉的陷阱'),
    ('122', '字符串方法进阶', 'translate、maketrans、casefold、removeprefix'),
    ('123', '格式化规范 format spec', 'datetime/list/dict 的自定义格式化'),
    ('124', '属性 property', 'getter/setter/deleter、缓存属性 cached_property'),
    ('125', '类方法与静态方法', 'classmethod 工厂、staticmethod 工具函数'),
]

ALGO = [  # 算法与数据结构
    ('126', '二分查找', '有序数组查找、bisect 模块'),
    ('127', '二分查找边界', '找第一个/最后一个满足条件的位置'),
    ('128', '冒泡排序', '相邻交换、提前退出优化'),
    ('129', '选择排序', '每轮选最小、交换次数分析'),
    ('130', '插入排序', '局部有序、希尔排序铺垫'),
    ('131', '归并排序', '分治合并、稳定性'),
    ('132', '快速排序', '枢轴划分、三路快排'),
    ('133', '堆排序与 heapq', '建堆、下沉、nlargest'),
    ('134', '计数排序', '非比较排序、适用场景'),
    ('135', '栈的两种实现', '列表栈、链表栈、括号匹配'),
    ('136', '队列与双端队列', 'deque、循环队列、滑动窗口'),
    ('137', '单调栈', '下一个更大元素'),
    ('138', '链表反转进阶', '迭代/递归/K 个一组'),
    ('139', '快慢指针', '环检测、找中点、找环入口'),
    ('140', '二叉树遍历', '前中后序递归与迭代'),
    ('141', '二叉树层序遍历', 'BFS、按层分组'),
    ('142', '二叉搜索树', '插入/查找/中序有序性'),
    ('143', '递归动态规划', '爬楼梯、记忆化'),
    ('144', '0-1 背包问题', '二维到一维滚动数组'),
    ('145', '最长公共子序列', 'DP 表格与回溯路径'),
    ('146', '回溯全排列', '排列、组合、剪枝'),
    ('147', '八皇后问题', '回溯 + 冲突检测'),
    ('148', '并查集', '路径压缩、按秩合并'),
    ('149', '图遍历 BFS/DFS', '邻接表、连通分量'),
    ('150', 'Dijkstra 最短路', '优先队列实现单源最短路'),
]

TOOLS = [  # 实用工具脚本
    ('151', 'JSON 读写', 'json.dump/load、中文与缩进'),
    ('152', 'CSV 读写', 'csv.reader/DictReader/写入'),
    ('153', '文本文件统计', '行数/词频/Top N'),
    ('154', '批量重命名', 'os.listdir 与路径处理（沙箱安全）'),
    ('155', '目录树遍历', 'os.walk、按扩展名筛选'),
    ('156', '正则提取信息', '分组、命名分组、findall'),
    ('157', '正则替换与校验', 'sub、邮箱/手机号校验'),
    ('158', '日志记录', 'logging 级别、格式化、文件输出'),
    ('159', '命令行参数', 'argparse 子命令与帮助'),
    ('160', '配置文件读取', 'configparser 读写 ini'),
    ('161', '环境变量与路径', 'os.environ、pathlib 路径拼接'),
    ('162', '文件去重', '按哈希去重、mtime 筛选'),
    ('163', '简单待办管理', '字典存任务、增删改查'),
    ('164', '通讯录管理', '类 + JSON 持久化'),
    ('165', '成绩统计报表', '平均/中位/分位数/等级'),
    ('166', '区间合并', '合并重叠时间段'),
    ('167', '版本号比较', '元组比较、语义化版本'),
    ('168', '数据校验器', '用注解做字段校验'),
    ('169', '简易模板渲染', 'str.format_map 替换占位符'),
    ('170', '差异对比', 'difflib 文本 diff'),
    ('171', 'IP 与网段计算', 'ipaddress 模块'),
    ('172', 'URL 解析与拼接', 'urllib.parse'),
    ('173', 'base64 与哈希', '编码/解码、md5/sha256'),
    ('174', '压缩与解压', 'zipfile / gzip'),
    ('175', '定时任务模拟', '时间轮思路、简易调度器'),
]

STDLIB = [  # 标准库专题
    ('176', 'collections.Counter', '计数、most_common、算术运算'),
    ('177', 'collections.defaultdict', '分组统计、树结构'),
    ('178', 'collections.OrderedDict 与 deque', '顺序字典、双端操作'),
    ('179', 'collections.namedtuple', '具名元组、默认值、_asdict'),
    ('180', 'itertools 组合', 'product/permutations/combinations'),
    ('181', 'itertools 迭代器', 'chain/cycle/islice/groupby'),
    ('182', 'itertools 累加与压缩', 'accumulate/pairwise/zip_longest'),
    ('183', 'heapq 优先队列', 'heappush/pop、合并有序流'),
    ('184', 'bisect 有序插入', 'insort、按权重随机'),
    ('185', 'math 常用函数', 'gcd/lcm/isqrt/comb/dist'),
    ('186', 'statistics 统计', 'mean/median/mode/stdev'),
    ('187', 'decimal 精确计算', '浮点误差、四舍五入 ROUND_HALF_UP'),
    ('188', 'fractions 分数', 'Fraction 运算与约分'),
    ('189', 'random 可复现随机', 'seed、choices、加权抽样'),
    ('190', 'datetime 时间运算', 'timedelta、时区、格式化'),
    ('191', 'zoneinfo 时区', 'Python 3.9+ 内置时区库'),
    ('192', 'calendar 日历', '某月日历、闰年、星期'),
    ('193', 'pathlib 路径操作', '路径拼接、后缀、遍历'),
    ('194', 'os.path vs pathlib', '两种风格对比与迁移'),
    ('195', 'shutil 文件操作', '复制/移动/删除/磁盘用量'),
    ('196', 'tempfile 临时文件', '临时目录与自动清理'),
    ('197', 'typing 进阶', 'TypedDict/Protocol/Literal/Generic'),
    ('198', 'struct 二进制打包', 'pack/unpack 字节序'),
    ('199', 'copy 深浅拷贝', '浅拷贝陷阱、deepcopy 循环引用'),
    ('200', 'threading 与 asyncio 概览', '线程锁、协程并发、性能对比'),
]

GROUPS = [
    ('101-125', MODERN),
    ('126-150', ALGO),
    ('151-175', TOOLS),
    ('176-200', STDLIB),
]

if __name__ == '__main__':
    total = 0
    nums = []
    for title, items in GROUPS:
        print(f'--- {title}: {len(items)} 题')
        for n, name, note in items:
            print(f'  {n} {name:24s} {note}')
            nums.append(n)
            total += 1
    print(f'\n合计 {total} 题')
    assert len(nums) == len(set(nums)), '编号重复'
    assert nums == [str(i) for i in range(101, 201)], '编号必须连续 101~200'
    print('编号连续且无重复 ✓')
