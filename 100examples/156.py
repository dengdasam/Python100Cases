# 题目：正则表达式提取信息
# 正则的难点不是写出来，而是写好之后能不能验证它「不多匹配也不少匹配」。
# 本例从一段杂乱的日志/文本里抽各种字段，并演示命名分组、非贪婪、回溯陷阱。

import re
from datetime import datetime

LOG = '''2026-12-01 09:15:23 INFO  [order] 用户 13812345678 下单 3 件，金额 ¥299.00
2026-12-01 09:16:02 WARN  [stock] 商品 SKU-10023 库存不足，剩余 1
2026-12-01 09:20:44 ERROR [pay] 支付失败 orderNo=SO20261201001 code=E1001
2026-12-02 10:01:10 INFO  [order] 用户 13900001111 下单 1 件，金额 ¥88.50
2026-12-02 10:05:33 ERROR [pay] 支付失败 orderNo=SO20261202007 code=E1003
杂行：这一行没有结构化格式
2026-12-03 14:22:00 INFO  [user] 新用户注册 13812345678@example.com'''

# 用命名分组，取字段时按名字取，比 group(1)/group(2) 可读得多
LINE_RE = re.compile(
    r'^(?P<date>\d{4}-\d{2}-\d{2})\s+'
    r'(?P<time>\d{2}:\d{2}:\d{2})\s+'
    r'(?P<level>INFO|WARN|ERROR)\s+'
    r'\[(?P<module>\w+)\]\s+'
    r'(?P<msg>.+)$'
)

PHONE_RE = re.compile(r'(?<!\d)(1[3-9]\d{9})(?!\d)')
EMAIL_RE = re.compile(r'[\w.+-]+@[\w-]+\.[\w.]+')
MONEY_RE = re.compile(r'¥\s*(\d+(?:\.\d{1,2})?)')
SKU_RE = re.compile(r'\bSKU-(?P<num>\d+)\b')
ORDER_RE = re.compile(r'orderNo=(?P<no>\w+)\s+code=(?P<code>\w+)')
QTY_RE = re.compile(r'下单\s*(\d+)\s*件')


def parse_log(text):
    """把日志解析成结构化记录，无法匹配的行单独收集。"""
    records, unparsed = [], []
    for line in text.splitlines():
        m = LINE_RE.match(line)
        if not m:
            unparsed.append(line)
            continue
        rec = m.groupdict()
        rec['dt'] = datetime.strptime(f'{rec["date"]} {rec["time"]}', '%Y-%m-%d %H:%M:%S')
        records.append(rec)
    return records, unparsed


def extract_all(text):
    """一次性抽取各类信息。"""
    return {
        '手机号': PHONE_RE.findall(text),
        '邮箱': EMAIL_RE.findall(text),
        '金额': [float(x) for x in MONEY_RE.findall(text)],
        'SKU编号': SKU_RE.findall(text),
        '订单信息': ORDER_RE.findall(text),
        '下单件数': [int(x) for x in QTY_RE.findall(text)],
    }


def mask_phone(text):
    """脱敏：保留前 3 后 4，中间打码。用命名分组做替换更清晰。"""
    return PHONE_RE.sub(lambda m: m.group(1)[:3] + '****' + m.group(1)[-4:], text)


def greedy_vs_lazy():
    """贪婪 vs 非贪婪：这是最容易踩的坑。"""
    html = '<b>加粗</b> 和 <i>斜体</i>'
    greedy = re.findall(r'<.+>', html)
    lazy = re.findall(r'<.+?>', html)
    return greedy, lazy


def catastrophic_demo():
    """回溯灾难：嵌套量词 (a+)+ 遇到长串会指数级变慢。这里只做到可控规模。"""
    import time
    bad = re.compile(r'^(a+)+$')
    good = re.compile(r'^a+$')
    results = []
    for n in (10, 16, 20):
        s = 'a' * n + '!'
        for name, pat in (('(a+)+$', bad), ('a+$', good)):
            t0 = time.perf_counter()
            pat.match(s)
            results.append((n, name, (time.perf_counter() - t0) * 1000))
    return results


if __name__ == '__main__':
    print('=== 原始文本 ===')
    for line in LOG.splitlines():
        print('  ' + line)
    print()

    print('=== 结构化解析 ===')
    records, unparsed = parse_log(LOG)
    print(f'  成功 {len(records)} 行，失败 {len(unparsed)} 行')
    print('  失败的行:', unparsed)
    print()
    print(f'  {"时间":20} {"级别":6} {"模块":8} 内容')
    for r in records:
        print(f'  {r["dt"].strftime("%m-%d %H:%M:%S"):20} {r["level"]:6} {r["module"]:8} {r["msg"][:30]}')
    print()

    print('=== 按级别统计 ===')
    from collections import Counter
    for level, n in Counter(r['level'] for r in records).most_common():
        print(f'  {level:6} {n}')
    print('  按模块:', dict(Counter(r['module'] for r in records)))
    print()

    print('=== 各类信息抽取 ===')
    for k, v in extract_all(LOG).items():
        print(f'  {k:8}: {v}')
    print()

    print('=== 手机号脱敏 ===')
    print('  ' + mask_phone('联系 13812345678 或 13900001111，座机 0571-88886666'))
    print('  注意 (?<!\\d) 与 (?!\\d) 的作用：防止匹配到更长数字串的一部分')
    print('  不加边界会怎样:', re.findall(r'1[3-9]\d{9}', '号码 138123456789 共12位'))
    print()

    print('=== 贪婪 vs 非贪婪 ===')
    g, l = greedy_vs_lazy()
    print('  贪婪 <.+>  :', g)
    print('  非贪婪 <.+?>:', l)
    print()

    print('=== 分组的三种写法 ===')
    s = '2026-12-07'
    print('  编号分组 :', re.match(r'(\d{4})-(\d{2})-(\d{2})', s).groups())
    print('  命名分组 :', re.match(r'(?P<y>\d{4})-(?P<m>\d{2})-(?P<d>\d{2})', s).groupdict())
    print('  非捕获(?:):', re.findall(r'(?:\d{4})-(\d{2})-(\d{2})', s))
    print()

    print('=== 回溯灾难对比（毫秒）===')
    for n, name, ms in catastrophic_demo():
        print(f'  {name:8} 长度 {n:2}: {ms:8.3f} ms')
    print('  (a+)+ 的增长是爆炸式的，写成 a+ 就没事——能用简单写法就别用嵌套量词')
