# 实例122：字符串方法进阶
#
# 题目：掌握实际项目里高频但少见的字符串方法：translate、maketrans、casefold、removeprefix 等。
#
# 程序分析：这些方法都是「返回新字符串」，不会修改原对象（字符串不可变）。
#           removeprefix/removesuffix 是 Python 3.9+ 新增，比切片更安全。

# 1) translate + maketrans：批量字符替换 / 删除
table = str.maketrans('abc', 'xyz')          # a->x, b->y, c->z
print('abcabc'.translate(table))

# 第三个参数是「要删除的字符」
table2 = str.maketrans('abc', 'xyz', ' ')
print('a b c abc'.translate(table2))

# 实战：把中文标点换成英文标点
punct = str.maketrans('，。！？；：', ',.!?;:')
print('你好，世界。'.translate(punct))

# 2) casefold：比 lower 更彻底的大小写折叠（适合比较，而非展示）
a = 'Straße'
b = 'STRASSE'
print('lower 比较:', a.lower() == b.lower())
print('casefold 比较:', a.casefold() == b.casefold())

# 3) removeprefix / removesuffix（3.9+），比切片安全
url = 'https://example.com/path'
print(url.removeprefix('https://'))
print(url.removeprefix('http://'))          # 不匹配时原样返回，不会误删

filename = 'report.csv'
print(filename.removesuffix('.csv'))

# 对比切片写法：如果前缀长度估错就会截错
print('切片写法:', url[len('https://'):])

# 4) startswith / endswith 支持元组
for name in ('a.png', 'b.jpg', 'c.txt'):
    print(name, '是图片' if name.endswith(('.png', '.jpg')) else '不是图片')

# 5) partition / rpartition：按分隔符切成三段
line = 'key=value=extra'
print(line.partition('='))
print(line.rpartition('='))

# 6) split 的 maxsplit 与 rsplit
print('a,b,c,d'.split(',', 2))
print('a,b,c,d'.rsplit(',', 2))

# 7) 对齐与填充
print('标题'.center(20, '='))
print('左侧'.ljust(10, '.'), '|')
print('右侧'.rjust(10, '.'), '|')
print('补零:', '42'.zfill(5))

# 8) 判断类方法
samples = ['abc123', 'ABC', '123', '   ', 'a b']
for s in samples:
    print(repr(s),
          'isalnum=', s.isalnum(),
          'isalpha=', s.isalpha(),
          'isdigit=', s.isdigit(),
          'isspace=', s.isspace())
