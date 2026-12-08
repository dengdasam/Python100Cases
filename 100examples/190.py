# -*- coding: utf-8 -*-
"""190. datetime 时间运算

知识点：
  1. date / time / datetime / timedelta 四个核心类型
  2. strftime 格式化与 strptime 解析（常用格式符速查）
  3. timedelta 加减、两个日期的差、总秒数
  4. 时间戳互转（带时区与不带时区完全不同！）
  5. naive vs aware：为什么业务代码几乎总是该用 aware datetime
  6. 月末日期计算、工作日计算、年龄计算等常见需求
"""

from datetime import datetime, date, time, timedelta, timezone


# ---------------------------------------------------------------- 类型
def demo_types():
    d = date(2026, 12, 7)
    t = time(14, 30, 45)
    dt = datetime(2026, 12, 7, 14, 30, 45)
    print('  date     ', d, f'  年 {d.year} 月 {d.month} 日 {d.day}')
    print('  time     ', t, f'  时 {t.hour} 分 {t.minute} 秒 {t.second}')
    print('  datetime ', dt)
    print('  组合     ', datetime.combine(d, t))
    print('  拆分     ', dt.date(), dt.time())

    # 今天 / 现在
    now = datetime.now()
    print('  now()    ', now.strftime('%Y-%m-%d %H:%M:%S'),
          '（含微秒，这里省掉）')
    print('  today()  ', date.today())
    print('  星期几    ', date.today().isoweekday(), '（1=周一）',
          ['周一', '周二', '周三', '周四', '周五', '周六', '周日'][date.today().weekday()])


# ------------------------------------------------------------ 格式化
def demo_format():
    dt = datetime(2026, 12, 7, 14, 30, 45, 123456)
    fmts = [
        ('%Y-%m-%d', '标准日期'),
        ('%Y/%m/%d %H:%M:%S', '常用日期时间'),
        ('%Y年%m月%d日', '中文'),
        ('%H:%M', '时分'),
        ('%I:%M %p', '12 小时制 + 上下午'),
        ('%a %A', '英文星期（简/全）'),
        ('%b %B', '英文月份（简/全）'),
        ('%j', '一年中的第几天'),
        ('%U / %W', '第几周（周日/周一开始）'),
        ('%f', '微秒 6 位'),
        ('%%', '字面百分号'),
    ]
    for fmt, desc in fmts:
        print(f'  {fmt:<22} → {dt.strftime(fmt):<28} {desc}')

    # %s 只在 Linux/macOS 的 glibc 下可用，Windows 会抛 ValueError
    try:
        print(f'  {"%s":<22} → {dt.strftime("%s"):<28} Linux 时间戳（非标准）')
    except ValueError:
        print(f'  {"%s":<22} → 本平台不支持（ValueError）    Linux 时间戳，要用 timestamp() 代替')

    print('  另两种写法：')
    print(f'  {"format()":<22} → {format(dt, "%Y-%m-%d %H:%M"):<28} 内置 format')
    print(f'  {"f-string":<22} → {f"{dt:%Y-%m-%d %H:%M}":<28} f-string 语法')
    print(f'  {"{:%Y-%m-%d}":<22} → {"{:%Y-%m-%d}".format(dt):<28} str.format 语法')

    print('  isoformat()             →', dt.isoformat())
    print('  isoformat(timespec=...) →',
          dt.isoformat(timespec='seconds'), '/',
          dt.isoformat(timespec='minutes'))
    print('  date.isoformat()        →', date(2026, 12, 7).isoformat())


def demo_parse():
    """strptime 解析：格式必须与字符串严格一致。"""
    cases = [
        ('2026-12-07', '%Y-%m-%d'),
        ('2026/12/07 14:30:45', '%Y/%m/%d %H:%M:%S'),
        ('07-12-2026', '%d-%m-%Y'),
        ('Dec 7 2026', '%b %d %Y'),
        ('2026-12-07T14:30:45', '%Y-%m-%dT%H:%M:%S'),
    ]
    for s, fmt in cases:
        try:
            print(f'  "{s:<22}" + {fmt:<22} → {datetime.strptime(s, fmt)}')
        except ValueError as e:
            print(f'  "{s}" 解析失败：{e}')

    print('  常见失败：')
    for s, fmt in [('2026-13-01', '%Y-%m-%d'),
                   ('2026-02-30', '%Y-%m-%d'),
                   ('2026/12/07', '%Y-%m-%d')]:
        try:
            datetime.strptime(s, fmt)
            print(f'    "{s}" 竟然成功了？')
        except ValueError as e:
            print(f'    "{s}" → {e}')

    # ISO 格式推荐用 fromisoformat（3.7+，3.11+ 支持更多变体）
    print('  fromisoformat("2026-12-07") →', datetime.fromisoformat('2026-12-07'))
    print('  fromisoformat("2026-12-07T14:30:45+08:00") →',
          datetime.fromisoformat('2026-12-07T14:30:45+08:00'))


# ----------------------------------------------------------- timedelta
def demo_timedelta():
    d1 = date(2026, 1, 1)
    d2 = date(2026, 12, 7)
    delta = d2 - d1
    print('  2026-01-01 → 2026-12-07')
    print('    相差         ', delta, '（days + seconds + 微秒）')
    print('    delta.days   ', delta.days)
    print('    总秒数        ', delta.total_seconds())

    # 各种加加减减
    base = datetime(2026, 12, 7, 14, 30)
    print('  基准            ', base)
    print('    +1 天         ', base + timedelta(days=1))
    print('    -7 天         ', base - timedelta(weeks=1))
    print('    +90 分钟      ', base + timedelta(minutes=90))
    print('    +1.5 小时     ', base + timedelta(hours=1.5))
    print('    +999 天       ', base + timedelta(days=999))

    # timedelta 之间可以运算
    a = timedelta(hours=2, minutes=30)
    b = timedelta(minutes=45)
    print('  timedelta 运算：')
    print('    ', a, '+', b, '=', a + b)
    print('    ', a, '* 3 =', a * 3)
    print('    ', a, '/ 2 =', a / 2)
    print('    ', a, '/', b, '=', a / b)

    # 总秒数转可读字符串
    secs = int(a.total_seconds())
    print(f'  {secs} 秒 = {secs // 3600} 时 {(secs % 3600) // 60} 分 {secs % 60} 秒')


# ------------------------------------------------------------ 时间戳
def demo_timestamp():
    utc_dt = datetime(2026, 12, 7, 6, 30, 0, tzinfo=timezone.utc)
    ts = utc_dt.timestamp()
    print('  UTC 时间        ', utc_dt)
    print('    timestamp()   ', ts)

    # 带时区还原
    back = datetime.fromtimestamp(ts, tz=timezone.utc)
    print('    还原           ', back, ' 一致:', back == utc_dt)

    # 本地时区还原（同一时间戳，不同时区显示不同钟点）
    local = datetime.fromtimestamp(ts)
    print('    本地时区还原    ', local)
    bj = datetime.fromtimestamp(ts, tz=timezone(timedelta(hours=8)))
    print('    UTC+8 还原      ', bj)

    # naive datetime 的 timestamp() 会按本地时区解释 —— 这是最大的坑
    naive = datetime(2026, 12, 7, 6, 30)
    print('  naive 的 timestamp()', naive.timestamp(),
          '← 按本机时区解释，跨机器结果不同！')
    print('  差值                ', naive.timestamp() - ts,
          '秒 = 时区偏移')


def demo_aware():
    """naive vs aware：业务代码几乎总该用 aware。"""
    naive = datetime(2026, 12, 7, 12, 0)
    aware = datetime(2026, 12, 7, 12, 0, tzinfo=timezone(timedelta(hours=8)))
    print('  naive          ', naive, '  tzinfo=', naive.tzinfo)
    print('  aware          ', aware, '  tzinfo=', aware.tzinfo)
    print('  naive == aware ?', naive == aware,
          '← 返回 False 而不是抛错，很容易被骗')
    print('  → 注意：== 在两者不可比时静默返回 False（Python 规定），')

    # 排序比较（<、>）才会抛错
    try:
        naive < aware
    except TypeError as e:
        print('    但 < 比较会抛 TypeError：', str(e)[:44])

    # 正确做法：给 naive 补上时区
    fixed = naive.replace(tzinfo=timezone(timedelta(hours=8)))
    print('  replace 补时区后', fixed, ' == aware ?', fixed == aware)

    # 时区转换
    tokyo = aware.astimezone(timezone(timedelta(hours=9)))
    utc = aware.astimezone(timezone.utc)
    print('  UTC+8 12:00 → 东京', tokyo.strftime('%H:%M'),
          '（+1 小时）')
    print('  UTC+8 12:00 → UTC ', utc.strftime('%H:%M'),
          '（-8 小时）')
    print('  同一时刻的不同表示，绝对时间不变：',
          tokyo.timestamp() == aware.timestamp() == utc.timestamp())

    print('  utcnow() 已废弃（返回 naive），改用 now(timezone.utc)：')
    print('    ', datetime.now(timezone.utc).isoformat(timespec='seconds'))


# --------------------------------------------------------- 常见需求
def demo_month_end():
    """月末日期：每月天数不同，靠 calendar.monthrange 最稳。"""
    import calendar
    print('  各月最后一天（2026）：')
    row = []
    for m in range(1, 13):
        last = calendar.monthrange(2026, m)[1]
        row.append(f'{m:>2}月:{last:>2}')
    for i in range(0, 12, 6):
        print('   ', '  '.join(row[i:i + 6]))

    # 下个月同一天（要处理月末越界）
    def add_month(d, n=1):
        y = d.year + (d.month - 1 + n) // 12
        m = (d.month - 1 + n) % 12 + 1
        day = min(d.day, calendar.monthrange(y, m)[1])
        return date(y, m, day)

    for d in [date(2026, 1, 31), date(2026, 1, 15), date(2026, 12, 31)]:
        print(f'    {d} + 1 个月 = {add_month(d)}')


def demo_weekday():
    """工作日计算。"""
    start = date(2026, 12, 1)
    print('  2026 年 12 月 1 日是',
          ['周一', '周二', '周三', '周四', '周五', '周六', '周日'][start.weekday()])

    # 下一个工作日
    WK = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    d = start
    n = 0
    while n < 3:
        d += timedelta(days=1)
        if d.weekday() < 5:
            n += 1
            print(f'    往后第 {n} 个工作日：{d}（{WK[d.weekday()]}）')

    # 两个日期之间有几个工作日（不排除法定节假日）
    def workdays(a, b):
        days = (b - a).days
        full, rest = divmod(days, 7)
        cnt = full * 5
        for i in range(rest + 1):
            if (a.weekday() + i) % 7 < 5:
                cnt += 1
        return cnt

    a, b = date(2026, 12, 1), date(2026, 12, 31)
    print(f'  {a} → {b} 共 {(b - a).days} 天，'
          f'其中工作日 {workdays(a, b)} 天')


def demo_age():
    """周岁计算：不能只看年份差，要看生日过没过。"""
    def age(birth, today):
        years = today.year - birth.year
        if (today.month, today.day) < (birth.month, birth.day):
            years -= 1
        return years

    cases = [
        (date(1990, 12, 7), date(2026, 12, 6)),
        (date(1990, 12, 7), date(2026, 12, 7)),
        (date(2000, 2, 29), date(2026, 2, 28)),
        (date(2000, 2, 29), date(2026, 3, 1)),
    ]
    print('  出生日期        今天          周岁')
    for b, t in cases:
        print(f'    {b}  {t}  {age(b, t)}')

    # 精确时长
    b = datetime(1990, 12, 7, 8, 30)
    t = datetime(2026, 12, 7, 14, 0)
    delta = t - b
    print(f'  从 {b} 到 {t}')
    print(f'    共 {delta.days} 天 = {delta.days / 365.2425:.3f} 年')
    print(f'    共 {delta.total_seconds():,.0f} 秒')


def demo_parse_duration():
    """把“1小时30分”这类中文时长解析成 timedelta。"""
    import re

    def parse_duration(s):
        pat = r'(?:(\d+)\s*(?:小时|时|h))?\s*(?:(\d+)\s*(?:分钟|分|m))?\s*(?:(\d+)\s*(?:秒|s))?'
        m = re.fullmatch(pat, s.strip())
        if not m or not any(m.groups()):
            raise ValueError(f'无法解析：{s}')
        h, mi, se = (int(x) if x else 0 for x in m.groups())
        return timedelta(hours=h, minutes=mi, seconds=se)

    for s in ['1小时30分', '2h', '45分钟', '90s', '1时20分30秒', '1h30m15s']:
        print(f'    "{s:<12}" → {parse_duration(s)}')


def main():
    print('=== 1. 四种核心类型 ===')
    demo_types()
    print('=== 2. strftime 格式化 ===')
    demo_format()
    print('=== 3. strptime 解析与常见错误 ===')
    demo_parse()
    print('=== 4. timedelta 时间运算 ===')
    demo_timedelta()
    print('=== 5. 时间戳互转 ===')
    demo_timestamp()
    print('=== 6. naive 与 aware ===')
    demo_aware()
    print('=== 7. 月末与跨月 ===')
    demo_month_end()
    print('=== 8. 工作日计算 ===')
    demo_weekday()
    print('=== 9. 年龄与时长 ===')
    demo_age()
    print('=== 10. 解析中文时长 ===')
    demo_parse_duration()


if __name__ == '__main__':
    main()
