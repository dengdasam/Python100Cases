# -*- coding: utf-8 -*-
"""192. calendar 日历

知识点：
  1. calendar.month / calendar 打印月历与年历
  2. isleap / leapdays：闰年判断与闰日计数
  3. monthrange 返回 (该月 1 号星期几, 天数)
  4. weekday / monthcalendar：程序可读的日历矩阵
  5. setfirstweekday 控制一周从周一还是周日开始
  6. 自定义日历：把月历渲染成表格，或标出特定日期（GitHub 贡献图思路）
"""

import calendar
from datetime import date


# ------------------------------------------------------------ 打印日历
def demo_print():
    calendar.setfirstweekday(calendar.MONDAY)    # 一周从周一开始（中文习惯）
    print('  2026 年 12 月：')
    print(calendar.month(2026, 12, w=2, l=1))

    print('  2026 年 12 月（带中文星期表头）：')
    print(calendar.month(2026, 12, w=3, l=1))

    # textcalendar 类可以重复配置
    tc = calendar.TextCalendar(firstweekday=calendar.MONDAY)
    print('  formatmonth 返回字符串，可直接写入文件')
    s = tc.formatmonth(2026, 1)
    print('  2026 年 1 月：')
    print(s)

    # 整年
    print('  2026 年第 1 季度：')
    print(calendar.quarter(2026, 1) if hasattr(calendar, 'quarter') else
          calendar.TextCalendar().formatyear(2026, 1, 1, 1, 3))


# ---------------------------------------------------------------- 闰年
def demo_leap():
    print('  闰年判断（能被 4 整除，但整百年要能被 400 整除）：')
    for y in [1900, 2000, 2024, 2025, 2100, 2400]:
        rules = {
            '4 的倍数': y % 4 == 0,
            '100 的倍数': y % 100 == 0,
            '400 的倍数': y % 400 == 0,
        }
        print(f'    {y}  isleap={calendar.isleap(y)!s:<5} '
              f'4:{rules["4 的倍数"]!s:<5} '
              f'100:{rules["100 的倍数"]!s:<5} '
              f'400:{rules["400 的倍数"]!s:<5} '
              f'2月{29 if calendar.isleap(y) else 28}天')

    print('  闰日计数 leapdays(2000, 2026) =', calendar.leapdays(2000, 2026),
          '（统计 [2000, 2026) 之间的闰年个数）')
    print('  2024 年到 2028 年之间：', calendar.leapdays(2024, 2029), '个闰年')

    # 为什么有闰年：一年实际 365.2422 天，四年补一天
    print('  格里高利历：365 + 1/4 - 1/100 + 1/400 =',
          365 + 1 / 4 - 1 / 100 + 1 / 400, '天')


def demo_monthrange():
    print('  2026 年各月 (首日星期, 天数)：')
    print('    月份  首日       天数')
    WK = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    for m in range(1, 13):
        first_wd, days = calendar.monthrange(2026, m)
        print(f'    {m:>2} 月  {WK[first_wd]:<4}（{first_wd}）  {days:>2} 天')

    print('  2026 年 2 月有', calendar.monthrange(2026, 2)[1], '天')
    print('  2024 年 2 月有', calendar.monthrange(2024, 2)[1], '天（闰年）')

    # 某一天是星期几：注意 calendar.weekday 是 0=周一，date.weekday 也一样
    d = date(2026, 12, 7)
    print(f'  {d} 是  calendar.weekday={calendar.weekday(d.year, d.month, d.day)}'
          f'（{WK[calendar.weekday(d.year, d.month, d.day)]}）')


# ---------------------------------------------------------- 日历矩阵
def demo_matrix():
    print('  2026 年 12 月的月历矩阵（周一开头，0 表示非本月）：')
    mat = calendar.monthcalendar(2026, 12)
    print('    周一 周二 周三 周四 周五 周六 周日')
    for week in mat:
        print('   ' + ' '.join(f'{d:>3}' if d else '  .' for d in week))
    print('  行数 =', len(mat), '（4~6 行不等）')

    print('  自定义周首日：周日开头')
    calendar.setfirstweekday(calendar.SUNDAY)
    mat2 = calendar.monthcalendar(2026, 12)
    print('    周日 周一 周二 周三 周四 周五 周六')
    for week in mat2:
        print('   ' + ' '.join(f'{d:>3}' if d else '  .' for d in week))
    calendar.setfirstweekday(calendar.MONDAY)   # 复原


def demo_weekday_names():
    print('  month_name（英文全称）:',
          [calendar.month_name[i] for i in range(1, 13)])
    print('  month_abbr（英文缩写）:',
          [calendar.month_abbr[i] for i in range(1, 13)])
    print('  day_name（英文全称）  :',
          [calendar.day_name[i] for i in range(7)])
    print('  day_abbr              :',
          [calendar.day_abbr[i] for i in range(7)])
    print('  month_name[0] / day_name[0] 都是空字符串，所以从 1 / 0 开始取要小心')

    # 中文星期/月份
    CN_WEEK = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    CN_MONTH = ['一月', '二月', '三月', '四月', '五月', '六月',
                '七月', '八月', '九月', '十月', '十一月', '十二月']
    print('  中文星期:', CN_WEEK)
    print('  中文月份:', CN_MONTH)

    # 本地化：locale 依赖系统，跨平台不可靠
    import locale
    print('  当前 locale:', locale.getlocale(locale.LC_TIME))


# ------------------------------------------------------- 实用：生成周
def demo_weeks():
    """把某个月按“周”分组，产出 (周一, 周日) 的区间。"""
    from datetime import timedelta

    def month_weeks(year, month):
        """返回该月每一周的 (开始日, 结束日)，只统计本月内的部分。"""
        first = date(year, month, 1)
        last_day = calendar.monthrange(year, month)[1]
        last = date(year, month, last_day)
        # 找到第一周的周一
        start = first - timedelta(days=first.weekday())
        out = []
        cur = start
        while cur <= last:
            wk_end = cur + timedelta(days=6)
            out.append((max(cur, first), min(wk_end, last)))
            cur = wk_end + timedelta(days=1)
        return out

    print('  2026 年 12 月按周切分：')
    for i, (s, e) in enumerate(month_weeks(2026, 12), 1):
        print(f'    第 {i} 周  {s} → {e}  共 {(e - s).days + 1} 天')

    print('  2026 年 2 月（2 月 1 日恰好是周日，所以首周只剩 1 天）：')
    for i, (s, e) in enumerate(month_weeks(2026, 2), 1):
        print(f'    第 {i} 周  {s} → {e}  共 {(e - s).days + 1} 天')


def demo_custom_table():
    """把月历渲染成带边框的 ASCII 表格，并标出指定日期。"""
    year, month = 2026, 12
    mark = {7: '会', 24: '假', 25: '假'}    # 日期 → 标记字符

    mat = calendar.monthcalendar(year, month)
    title = f'{year} 年 {month} 月'
    print('  ' + title.center(29))
    print('  ┌' + '────' * 7 + '┐')
    print('  │' + '│'.join(f' {w} ' for w in ['一', '二', '三', '四', '五', '六', '日'])
          + '│')
    for week in mat:
        print('  ├' + '────' * 7 + '┤')
        cells = []
        for d in week:
            if d == 0:
                cells.append('    ')
            else:
                suffix = mark.get(d, ' ')
                cells.append(f'{d:>2}{suffix} ')
        print('  │' + '│'.join(cells) + '│')
    print('  └' + '────' * 7 + '┘')
    print('  图例：会=会议  假=休假')

    # 更朴素的标记法：星号紧跟在数字后面
    print('  用 * 标出有安排的日期：')
    for week in mat:
        line = []
        for d in week:
            if d == 0:
                line.append('  . ')
            elif d in mark:
                line.append(f'{d:>2}* ')
            else:
                line.append(f'{d:>2}  ')
        print('   ' + ''.join(line))
    print('  标记的日期：', sorted(mark))


def demo_heatmap():
    """GitHub 贡献图思路：把一年渲染成一行 7 列 × 53 行的矩阵。"""
    print('  2026 年按“周”排的日历骨架（每行一周，周一~周日）：')
    # 2026-01-01 是周四，所以第一周前面要补空
    jan1 = date(2026, 1, 1)
    lead = jan1.weekday()          # 0=周一，说明前面空 3 格
    print(f'  2026-01-01 是周{jan1.weekday() + 1}，前面空 {lead} 格')

    days = [0] * lead + list(range(1, 366))
    weeks = [days[i:i + 7] for i in range(0, len(days), 7)]
    if len(weeks[-1]) < 7:
        weeks[-1] += [0] * (7 - len(weeks[-1]))

    print('    周   一  二  三  四  五  六  日')
    for i, w in enumerate(weeks, 1):
        if i in (1, 2, len(weeks) - 1, len(weeks)):
            cells = ' '.join(f'{d:>3}' if d else '  .' for d in w)
            print(f'    {i:>2}  {cells}')

    print(f'  总周数 {len(weeks)}，总天数 {sum(1 for d in days if d)}')


def demo_stats():
    """日期相关的统计：每月 13 号落在星期几的分布。"""
    from collections import Counter
    cnt = Counter()
    for y in range(2000, 2051):
        for m in range(1, 13):
            cnt[calendar.weekday(y, m, 13)] += 1
    WK = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    total = sum(cnt.values())
    print(f'  2000-2050 年（{total} 个月）每月 13 号落在：')
    for wd in range(7):
        bar = '#' * (cnt[wd] // 2)
        print(f'    {WK[wd]}  {cnt[wd]:>3} 次  {cnt[wd] / total * 100:>5.2f}%  {bar}')
    mx = max(cnt.values())
    mn = min(cnt.values())
    print(f'  最多的 {WK[cnt.most_common(1)[0][0]]} {mx} 次，'
          f'最少的 {WK[[k for k, v in cnt.items() if v == mn][0]]} {mn} 次')
    print('  → 51 年不是 400 年（格里高利历完整周期）的整数倍，')
    print('    因此这里的偏差主要来自取样区间，而非“13 号星期五”的传说')
    print('    统计上 13 号落在周五的概率略高于 1/7，但差异极小')

    # 400 年完整周期会精确回归：总天数 146097，是 7 的倍数
    print('  400 年 = 146097 天 = 7 × 20871，正好整除，所以日历 400 年一循环')
    print('  验证：146097 % 7 =', 146097 % 7)

    # 某年某月有几个周一
    def count_weekday(year, month, wd):
        return sum(1 for w in calendar.monthcalendar(year, month) if w[wd])

    print('  2026 年各月的周一数量：',
          [count_weekday(2026, m, 0) for m in range(1, 13)])
    print('  2026 年各月的周日数量：',
          [count_weekday(2026, m, 6) for m in range(1, 13)])
    print('  → 每月某个星期几出现 4 次或 5 次，取决于该月天数和首日')


def main():
    print('=== 1. 打印月历与年历 ===')
    demo_print()
    print('=== 2. 闰年判断 ===')
    demo_leap()
    print('=== 3. monthrange 每月首日与天数 ===')
    demo_monthrange()
    print('=== 4. 月历矩阵 ===')
    demo_matrix()
    print('=== 5. 月份/星期名称 ===')
    demo_weekday_names()
    print('=== 6. 按月切周 ===')
    demo_weeks()
    print('=== 7. 自定义表格与高亮 ===')
    demo_custom_table()
    print('=== 8. 全年日历骨架（贡献图思路）===')
    demo_heatmap()
    print('=== 9. 日期统计 ===')
    demo_stats()


if __name__ == '__main__':
    main()
