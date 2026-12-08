# 题目：CSV 文件的读写
# 关键点：
#   - 一定要用 newline='' 打开文件，否则 Windows 上会多出空行
#   - 一定要用 encoding='utf-8-sig' 写入，Excel 才能正确识别中文（带 BOM）
#   - csv 模块会自动处理引号转义、字段内含逗号和换行的情况
#   - 读的时候用 csv.DictReader，按列名取值比按下标可靠

import csv
import io
import os
import tempfile
from collections import defaultdict


CSV_TEXT = '''姓名,学科,分数,备注
张三,语文,88,正常
李四,语文,92,"含逗号,需转义"
王五,语文,75,
张三,数学,95,优秀
李四,数学,58,需补考
王五,数学,82,正常
张三,英语,79,
'''


def load_from_string(text):
    """从字符串读 CSV，等价于从文件读，调试时更方便。"""
    reader = csv.DictReader(io.StringIO(text))
    return reader.fieldnames, list(reader)


def average_by_subject(rows):
    acc = defaultdict(list)
    for r in rows:
        acc[r['学科']].append(float(r['分数']))
    return {k: (sum(v) / len(v), len(v), min(v), max(v)) for k, v in acc.items()}


def top_scorer(rows):
    return max(rows, key=lambda r: float(r['分数']))


def total_by_student(rows):
    acc = defaultdict(float)
    for r in rows:
        acc[r['姓名']] += float(r['分数'])
    return dict(sorted(acc.items(), key=lambda kv: -kv[1]))


def write_csv(path, fieldnames, rows):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    return os.path.getsize(path)


def read_csv(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)


def detect_quote_trap():
    """不写 newline='' 会怎样？用内存流复现。"""
    buf = io.StringIO()
    csv.writer(buf).writerow(['a', 'b'])
    csv.writer(buf).writerow([1, 2])
    return buf.getvalue()


if __name__ == '__main__':
    print('=== 原始 CSV ===')
    for i, line in enumerate(CSV_TEXT.strip().splitlines(), 1):
        print(f'  {i}. {line}')
    print()

    fields, rows = load_from_string(CSV_TEXT)
    print('=== 解析结果 ===')
    print('  列名:', fields)
    print('  行数:', len(rows))
    print('  第一行:', rows[0])
    print('  带引号那行:', rows[1])
    print('  末列空值:', repr(rows[2]['备注']), '(空字符串，不是 None)')
    print()

    print('=== 按学科统计（平均 / 人数 / 最低 / 最高）===')
    for subj, (avg, n, lo, hi) in sorted(average_by_subject(rows).items()):
        print(f'  {subj}: 平均 {avg:.2f}，{n} 人，{lo:.0f} ~ {hi:.0f}')
    print()

    print('=== 按学生总分排序 ===')
    for name, total in total_by_student(rows).items():
        courses = sum(1 for r in rows if r['姓名'] == name)
        print(f'  {name}: 总分 {total:.0f}，{courses} 科，平均 {total / courses:.1f}')
    print()

    best = top_scorer(rows)
    print(f'=== 最高分 ===')
    print(f'  {best["姓名"]} 的 {best["学科"]} 得 {best["分数"]} 分')
    print()

    print('=== 文件往返 ===')
    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, 'scores.csv')
        size = write_csv(path, fields, rows)
        print(f'  写入 {size} 字节（含 UTF-8 BOM）')
        f2, r2 = read_csv(path)
        print('  列名一致:', f2 == fields)
        print('  数据一致:', r2 == rows)

        # 检查 BOM：Excel 靠这 3 个字节识别 UTF-8
        with open(path, 'rb') as f:
            head = f.read(3)
        print('  文件头字节:', head, '是 BOM:', head == b'\xef\xbb\xbf')

        # 再写一份纯 UTF-8（无 BOM）对比
        no_bom = os.path.join(td, 'nobom.csv')
        with open(no_bom, 'w', encoding='utf-8', newline='') as f:
            csv.writer(f).writerows([fields] + [[r[k] for k in fields] for r in rows])
        with open(no_bom, 'rb') as f:
            print('  无 BOM 文件头:', f.read(3), '（Excel 打开会乱码）')
    print()

    print('=== newline 参数的影响 ===')
    print('  指定 newline="" 的产出:', repr(detect_quote_trap()))
    print('  在 Windows 上若省略，每行后会变成 \\r\\n\\r\\n，读到空行')
