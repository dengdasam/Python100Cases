# 题目：学生成绩报表（统计与排名）
# 报表类任务的固定套路：
#   1. 读原始数据
#   2. 逐项计算（总分、平均分、排名、等级）
#   3. 做交叉分析（各科平均、分数段分布、班级对比）
#   4. 输出对齐的表格
#
# 排名要处理「并列」：同分同名次，下一名次跳号（1,1,3 而不是 1,1,2）。

from collections import defaultdict


STUDENTS = [
    # 姓名, 班级, 语文, 数学, 英语
    ('张三', '一班', 88, 95, 79),
    ('李四', '一班', 92, 58, 85),
    ('王五', '一班', 75, 82, 90),
    ('赵六', '二班', 96, 91, 88),
    ('钱七', '二班', 68, 72, 61),
    ('孙八', '二班', 85, 85, 85),
    ('周九', '三班', 55, 48, 72),
    ('吴十', '三班', 99, 100, 97),
]

SUBJECTS = ['语文', '数学', '英语']


def build_records(rows):
    out = []
    for name, cls, *scores in rows:
        total = sum(scores)
        out.append({
            'name': name, 'cls': cls,
            'scores': dict(zip(SUBJECTS, scores)),
            'total': total,
            'avg': total / len(scores),
        })
    return out


def add_rank(records):
    """竞赛排名法：分数相同名次相同，后续跳名次。"""
    ordered = sorted(records, key=lambda r: -r['total'])
    rank = 0
    prev = None
    for i, r in enumerate(ordered, 1):
        if r['total'] != prev:
            rank = i
            prev = r['total']
        r['rank'] = rank
    return ordered


def grade(score):
    for threshold, g in ((90, 'A'), (80, 'B'), (70, 'C'), (60, 'D')):
        if score >= threshold:
            return g
    return 'E'


def subject_stats(records):
    out = {}
    for subj in SUBJECTS:
        vals = [r['scores'][subj] for r in records]
        n = len(vals)
        mean = sum(vals) / n
        # 总体标准差（除以 n 而不是 n-1，因为这就是全体而非抽样）
        var = sum((v - mean) ** 2 for v in vals) / n
        out[subj] = {
            '平均': round(mean, 2),
            '最高': max(vals),
            '最低': min(vals),
            '标准差': round(var ** 0.5, 2),
            '及格率': f'{sum(1 for v in vals if v >= 60) / n:.0%}',
        }
    return out


def score_distribution(records, subj=None):
    """分数段分布：按 10 分一档。"""
    buckets = {'90-100': 0, '80-89': 0, '70-79': 0, '60-69': 0, '0-59': 0}
    for r in records:
        vals = [r['scores'][subj]] if subj else list(r['scores'].values())
        for v in vals:
            if v >= 90:
                buckets['90-100'] += 1
            elif v >= 80:
                buckets['80-89'] += 1
            elif v >= 70:
                buckets['70-79'] += 1
            elif v >= 60:
                buckets['60-69'] += 1
            else:
                buckets['0-59'] += 1
    return buckets


def class_compare(records):
    by_cls = defaultdict(list)
    for r in records:
        by_cls[r['cls']].append(r['total'])
    # 中文数字要显式映射，isDigit() 对「三」「二」返回 False
    CN_NUM = {'一': 1, '二': 2, '三': 3, '四': 4, '五': 5,
              '六': 6, '七': 7, '八': 8, '九': 9, '十': 10}

    def cls_key(c):
        num = ''.join(ch for ch in c if ch.isdigit())
        if num:
            return (int(num), c)
        for ch in c:
            if ch in CN_NUM:
                return (CN_NUM[ch], c)
        return (999, c)

    out = {}
    for cls in sorted(by_cls, key=cls_key):
        totals = by_cls[cls]
        out[cls] = {
            '人数': len(totals),
            '总分平均': round(sum(totals) / len(totals), 1),
            '最高': max(totals),
            '最低': min(totals),
        }
    return out


def weak_subject(record):
    """找出该生最弱的一科，用于个性化建议。"""
    return min(record['scores'].items(), key=lambda kv: kv[1])


def width(s):
    return sum(2 if ord(c) > 127 else 1 for c in str(s))


def pad(s, n, align='<'):
    s = str(s)
    w = n - width(s)
    if align == '>':
        return ' ' * w + s
    return s + ' ' * w


def render_table(headers, rows, aligns=None):
    aligns = aligns or ['<'] * len(headers)
    widths = [width(h) for h in headers]
    for row in rows:
        for i, c in enumerate(row):
            widths[i] = max(widths[i], width(c))
    line = '  ' + ' | '.join(pad(h, widths[i]) for i, h in enumerate(headers))
    sep = '  ' + '-+-'.join('-' * w for w in widths)
    body = ['  ' + ' | '.join(pad(c, widths[i], aligns[i]) for i, c in enumerate(row))
            for row in rows]
    return [line, sep] + body


if __name__ == '__main__':
    records = build_records(STUDENTS)
    ranked = add_rank(records)

    print('=== 总分排名 ===')
    rows = [[r['rank'], r['name'], r['cls'],
             r['scores']['语文'], r['scores']['数学'], r['scores']['英语'],
             r['total'], f'{r["avg"]:.1f}', grade(r['avg'])]
            for r in ranked]
    for line in render_table(
            ['名次', '姓名', '班级', '语文', '数学', '英语', '总分', '平均', '等级'],
            rows, ['>', '<', '<', '>', '>', '>', '>', '>', '^']):
        print(line)
    print()

    print('=== 并列名次验证 ===')
    print('  本次 8 人总分互不相同:', [r['total'] for r in ranked])
    print('  所以名次是 1~8:', [r['rank'] for r in ranked])
    # 构造一组有并列的数据，单独验证「1,1,3」规则
    demo = [{'name': n, 'total': t} for n, t in
            [('甲', 280), ('乙', 265), ('丙', 265), ('丁', 240), ('戊', 230)]]
    add_rank(demo)
    print('  一组有并列的样例（总分 280,265,265,240,230）:')
    print('    名次 =', [d['rank'] for d in demo], '  <- 并列第 2 后直接跳到第 4')
    print()

    print('=== 各科统计 ===')
    stats = subject_stats(records)
    rows = [[s, v['平均'], v['最高'], v['最低'], v['标准差'], v['及格率']]
            for s, v in stats.items()]
    for line in render_table(['科目', '平均', '最高', '最低', '标准差', '及格率'],
                             rows, ['<', '>', '>', '>', '>', '>']):
        print(line)
    print()

    print('=== 分数段分布（全部科目合计）===')
    dist = score_distribution(records)
    total_vals = len(records) * len(SUBJECTS)
    for bucket, n in dist.items():
        bar = '█' * n
        print(f'  {bucket:8} {n:2} 个 ({n / total_vals:>5.0%}) {bar}')
    print()

    print('=== 分科分布（数学）===')
    for bucket, n in score_distribution(records, '数学').items():
        print(f'  {bucket:8} {n:2} {"█" * n}')
    print()

    print('=== 班级对比 ===')
    cc = class_compare(records)
    rows = [[c, v['人数'], v['总分平均'], v['最高'], v['最低']] for c, v in cc.items()]
    for line in render_table(['班级', '人数', '总分平均', '最高', '最低'],
                             rows, ['<', '>', '>', '>', '>']):
        print(line)
    print()

    print('=== 每人最弱科目 ===')
    for r in ranked:
        subj, score = weak_subject(r)
        flag = '  <- 不及格' if score < 60 else ''
        print(f'  {pad(r["name"], 8)} 最弱 {subj} {score} 分{flag}')
    print()

    print('=== 需重点关注（有不及格科目）===')
    weak = [r for r in records if any(v < 60 for v in r['scores'].values())]
    for r in weak:
        bad = [f'{s}{v}' for s, v in r['scores'].items() if v < 60]
        print(f'  {r["name"]}（{r["cls"]}）: {", ".join(bad)}')
    print(f'  共 {len(weak)}/{len(records)} 人')
