# -*- coding: utf-8 -*-
"""191. zoneinfo 时区

知识点：
  1. Python 3.9+ 内置 zoneinfo，替代第三方 pytz
  2. ZoneInfo("Asia/Shanghai") 用 IANA 时区名
  3. astimezone 互转、跨时区会议时间换算
  4. 夏令时（DST）陷阱：不存在的时刻与重复的时刻
  5. ZoneInfo 是不可变对象，可作为 dict 键、可缓存
  6. Windows 上需要 tzdata 包（pip install tzdata）

注意：本示例在缺少系统时区数据库时会自动降级，用固定偏移演示。
"""

from datetime import datetime, timedelta, timezone
import sys

# ---------------------------------------------------------- 可用性探测
try:
    from zoneinfo import ZoneInfo, available_timezones, ZoneInfoNotFoundError
    try:
        ZoneInfo('Asia/Shanghai')
        HAS_ZONEINFO = True
    except (ZoneInfoNotFoundError, ValueError):
        HAS_ZONEINFO = False
except ImportError:                       # Python < 3.9
    HAS_ZONEINFO = False
    ZoneInfo = None


if not HAS_ZONEINFO:
    print('【提示】当前环境缺少 IANA 时区数据库（zoneinfo）。')
    print('        Windows 下执行 pip install tzdata 即可启用完整示例。')
    print('        下面用固定偏移量演示等效逻辑。')
    print()
    SHANGHAI = timezone(timedelta(hours=8), 'CST')
    TOKYO = timezone(timedelta(hours=9), 'JST')
    NEWYORK = timezone(timedelta(hours=-5), 'EST')
    LONDON = timezone(timedelta(hours=0), 'GMT')
else:
    SHANGHAI = ZoneInfo('Asia/Shanghai')
    TOKYO = ZoneInfo('Asia/Tokyo')
    NEWYORK = ZoneInfo('America/New_York')      # 有夏令时
    LONDON = ZoneInfo('Europe/London')          # 有夏令时


# ------------------------------------------------------------------ 基础
def demo_basic():
    print('  zoneinfo 是否可用:', HAS_ZONEINFO,
          '  Python', f'{sys.version_info.major}.{sys.version_info.minor}')
    print('  上海时区对象      ', SHANGHAI, '  tzname=',
          datetime(2026, 7, 1, tzinfo=SHANGHAI).tzname())
    print('  东京时区对象      ', TOKYO, '  tzname=',
          datetime(2026, 7, 1, tzinfo=TOKYO).tzname())

    # 创建带时区的 datetime
    dt = datetime(2026, 12, 7, 14, 30, tzinfo=SHANGHAI)
    print('  构造              ', dt)
    print('  isoformat         ', dt.isoformat())
    print('  utcoffset         ', dt.utcoffset())
    print('  timestamp         ', dt.timestamp())

    # 从这个时刻出发，看各地几点
    print('  同一时刻在不同时区：')
    for name, tz in [('上海', SHANGHAI), ('东京', TOKYO),
                     ('伦敦', LONDON), ('纽约', NEWYORK)]:
        local = dt.astimezone(tz)
        print(f'    {name:<4} {local.strftime("%Y-%m-%d %H:%M")}  '
              f'{local.tzname():<4} {local.strftime("%z")}')


def demo_convert():
    """时区转换：绝对时刻不变，只换显示。"""
    base = datetime(2026, 7, 1, 12, 0, tzinfo=SHANGHAI)   # 7 月：纽约有夏令时
    print('  基准（7 月）', base.isoformat(), '=', base.tzname())
    for name, tz in [('东京', TOKYO), ('伦敦', LONDON), ('纽约', NEWYORK)]:
        v = base.astimezone(tz)
        print(f'    → {name:<4} {v.isoformat()}  偏移 {v.utcoffset()}')

    print('  基准（1 月，纽约是冬令时）')
    base_w = datetime(2026, 1, 15, 12, 0, tzinfo=SHANGHAI)
    v = base_w.astimezone(NEWYORK)
    print(f'    → 纽约 {v.isoformat()}  偏移 {v.utcoffset()}')
    print('  → 纽约 7 月 -4 小时、1 月 -5 小时，夏令时自动处理')

    print('  北京时间 vs UTC 固定偏移，全年都是 8 小时（中国不实行夏令时）')
    for m in [1, 7]:
        d = datetime(2026, m, 1, 12, 0, tzinfo=SHANGHAI).astimezone(timezone.utc)
        print(f'    {m} 月 12:00 上海 → UTC {d.strftime("%H:%M")}')


def demo_meeting():
    """跨时区排会议：给出各地本地时间。"""
    # 会议时间以北京时间 2026-12-08 09:00 为准
    meeting = datetime(2026, 12, 8, 9, 0, tzinfo=SHANGHAI)
    print('  会议（北京时间为准）', meeting.strftime('%Y-%m-%d %H:%M'))
    zones = [('北京', SHANGHAI), ('东京', TOKYO),
             ('伦敦', LONDON), ('纽约', NEWYORK)]
    print('  各地本地时间：')
    for name, tz in zones:
        v = meeting.astimezone(tz)
        day_note = ''
        # 判断相对北京是否跨日
        if v.date() > meeting.date():
            day_note = '（次日）'
        elif v.date() < meeting.date():
            day_note = '（前一日）'
        hour = v.hour
        if 8 <= hour < 18:
            comfort = '工作时段'
        elif 6 <= hour < 22:
            comfort = '勉强可接受'
        else:
            comfort = '深夜，不合适'
        print(f'    {name:<4} {v.strftime("%m-%d %H:%M")} {day_note:<6} {comfort}')

    # 找一个所有人都处在 7:00-22:00 的时间窗
    print('  在北京时间当天 0:00-23:00 里寻找合适的会议时段：')
    good = []
    base = datetime(2026, 12, 8, 0, 0, tzinfo=SHANGHAI)
    for h in range(24):
        t = base + timedelta(hours=h)
        if all(7 <= t.astimezone(tz).hour < 22 for _, tz in zones):
            good.append(h)
    print('    北京时间的合适小时:', good if good else '无（时差过大）')
    if good:
        print('    例：北京 {}:00 → 各地'.format(good[0]))
        t = base + timedelta(hours=good[0])
        for name, tz in zones:
            print(f'      {name:<4} {t.astimezone(tz).strftime("%H:%M")}')


def demo_dst():
    """夏令时（DST）的两个经典陷阱。"""
    if not HAS_ZONEINFO:
        print('  跳过（需要真实 tzdata 才能演示 DST）')
        return

    # 陷阱 1：不存在的时刻（春季调快一小时，2:30 从未存在）
    # 美国 2026-03-08 02:00 → 03:00
    print('  春季跳快（America/New_York 2026-03-08）')
    gap = datetime(2026, 3, 8, 2, 30, tzinfo=NEWYORK)
    print('    构造 02:30          ', gap.isoformat())
    print('    它的 UTC 偏移        ', gap.utcoffset(), '（仍按冬令时 -05:00 解释）')
    print('    转成 UTC 再转回      ',
          gap.astimezone(timezone.utc).astimezone(NEWYORK).isoformat())
    print('    → 输入 02:30，回来变成 03:30：这个钟点在当天根本不存在，')
    print('      落进“弹簧缝”里，签到/定时任务要特别小心')

    # 陷阱 2：重复的时刻（秋季调回一小时，1:30 出现两次）
    print('  秋季调回（America/New_York 2026-11-01）')
    for fold in [0, 1]:
        d = datetime(2026, 11, 1, 1, 30, tzinfo=NEWYORK, fold=fold)
        print(f'    fold={fold}  {d.isoformat()}  '
              f'UTC 偏移 {d.utcoffset()}  → UTC {d.astimezone(timezone.utc).strftime("%H:%M")}')
    print('    → 同一钟点出现两次，fold 区分“第一次”和“第二次”')

    # 中国没有夏令时，比较安全
    print('  中国：', datetime(2026, 3, 8, 2, 30, tzinfo=SHANGHAI).isoformat(),
          '/', datetime(2026, 11, 1, 1, 30, tzinfo=SHANGHAI).isoformat(),
          '（全年固定 +08:00）')


def demo_pitfalls():
    """几个常见错误写法。"""
    print('   1) 用 replace(tzinfo=...) 做时区转换是错的')
    dt_utc = datetime(2026, 12, 7, 6, 0, tzinfo=timezone.utc)
    wrong = dt_utc.replace(tzinfo=SHANGHAI)
    right = dt_utc.astimezone(SHANGHAI)
    print('      UTC 时间      ', dt_utc.isoformat())
    print('      replace（错）  ', wrong.isoformat(),
          f'  timestamp {wrong.timestamp():.0f}')
    print('      astimezone（对）', right.isoformat(),
          f'  timestamp {right.timestamp():.0f}')
    print('      → replace 只改标签不改实际时刻，时间“瞬移”了 8 小时')

    print('   2) 用 pytz 的老习惯 localize() 在 zoneinfo 上不存在')
    print('      zoneinfo 直接 datetime(..., tzinfo=ZoneInfo(...)) 就行')
    print('      pytz 的 localize 反而会因为 tzinfo 共享状态出 bug')

    print('   3) 时区名不要自己拼偏移字符串')
    print('      ✅ "Asia/Shanghai"  ❌ "UTC+8"（IANA 里没有 UTC+8 这个名字）')
    print('      ✅ 固定偏移用 timezone(timedelta(hours=8))')

    print('   4) ZoneInfo 对象可缓存复用，创建有开销')
    z1 = SHANGHAI
    print('      ZoneInfo 是 hashable 的，可作 dict 键:', hash(z1) is not None)


def demo_list_zones():
    """列出可用时区（数量很大，只统计）。"""
    if not HAS_ZONEINFO:
        print('  跳过（需要 tzdata）')
        return
    zones = sorted(available_timezones())
    print(f'  可用时区总数 {len(zones)}')
    print('  前 5 个  ', zones[:5])
    print('  中国相关  ', [z for z in zones if z in (
        'Asia/Shanghai', 'Asia/Hong_Kong', 'Asia/Macau',
        'Asia/Taipei', 'Asia/Urumqi')])
    print('  常见时区  ', ['UTC', 'Asia/Shanghai', 'Asia/Tokyo',
                          'Europe/London', 'America/New_York',
                          'America/Los_Angeles', 'Australia/Sydney'])
    print('  提示：中国大陆统一使用 Asia/Shanghai（+08:00）；')
    print('        Asia/Urumqi 在 IANA 库里指 +06:00，仅作技术条目存在，')
    print('        业务代码请一律使用 Asia/Shanghai。')


def main():
    print('=== 1. zoneinfo 基础 ===')
    demo_basic()
    print('=== 2. 时区互转 ===')
    demo_convert()
    print('=== 3. 跨时区会议安排 ===')
    demo_meeting()
    print('=== 4. 夏令时陷阱 ===')
    demo_dst()
    print('=== 5. 常见错误写法 ===')
    demo_pitfalls()
    print('=== 6. 可用时区列表 ===')
    demo_list_zones()


if __name__ == '__main__':
    main()
