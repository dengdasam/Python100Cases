# -*- coding: utf-8 -*-
"""095. 用 dateutil 灵活解析日期字符串

原始示例依赖第三方库 dateutil：
    from dateutil import parser
    dt = parser.parse("Aug 28 2015 12:00AM")

这里改成双路径：优先用 dateutil（能自动识别各种格式），
没有安装时用标准库的 datetime 手工降级，保证任何环境都能运行。
"""

TEXT = 'Aug 28 2015 12:00AM'

print(f'待解析文本：{TEXT!r}')
print('期望结果：  2015-08-28 00:00:00')
print()

try:
    from dateutil import parser
    HAVE_DATEUTIL = True
except ImportError:
    HAVE_DATEUTIL = False

if HAVE_DATEUTIL:
    dt = parser.parse(TEXT)
    print('[使用 dateutil]')
    print('  dt =', dt)
    print('  类型  ', type(dt).__name__)
    print()
    print('  dateutil 的优势：不用写格式串，能猜出各种写法')
    for s in ['2015-08-28', '28/08/2015', 'Aug 28 2015', '2015年8月28日',
              'Fri, 28 Aug 2015 12:00:00 +0800']:
        try:
            print(f'    {s!r:<38} -> {parser.parse(s)}')
        except Exception as e:
            print(f'    {s!r:<38} -> 解析失败 ({type(e).__name__})')
else:
    from datetime import datetime
    print('[未安装 dateutil，使用标准库降级]')
    dt = datetime.strptime(TEXT, '%b %d %Y %I:%M%p')
    print('  dt =', dt)
    print('  类型  ', type(dt).__name__)
    print()
    print('  标准库需要为每种格式单独写格式串：')
    cases = [
        ('2015-08-28', '%Y-%m-%d'),
        ('28/08/2015', '%d/%m/%Y'),
        ('Aug 28 2015', '%b %d %Y'),
    ]
    for s, fmt in cases:
        try:
            print(f'    {s!r:<20} + {fmt!r:<14} -> '
                  f'{datetime.strptime(s, fmt)}')
        except ValueError as e:
            print(f'    {s!r:<20} -> 失败: {e}')
    print()
    print('  安装 dateutil 后可以自动识别：pip install python-dateutil')

print()
print('两种方式的取舍：')
print('  - 标准库 strptime  -- 零依赖，但格式串必须与输入严格一致')
print('  - dateutil.parse    -- 容错强，代价是引入第三方依赖')
print('  - 生产建议：只处理自家生成的格式时用标准库；')
print('    要解析用户随意输入或外部系统的不定格式时才上 dateutil。')
