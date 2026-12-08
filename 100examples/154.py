# 题目：批量重命名文件
# 批量改名的核心是「先算方案，再做确认，最后执行」——
# 绝不能边算边改，否则改到一半出错就无法回滚。
#
# 三个必查项：
#   1. 新名字是否已存在（会覆盖别人的文件）
#   2. 是否有两个文件映射到同一个新名字（互相覆盖）
#   3. 是否有非法字符（Windows 上 \ / : * ? " < > | 都不能用）
#
# 全部用临时目录演示，不碰真实文件。

import os
import re
import tempfile
from pathlib import Path

ILLEGAL = set('\\/:*?"<>|')


def plan_rename(files, rule):
    """生成 [(旧名, 新名)]，不执行任何实际改动。rule: 旧名 -> 新名。"""
    return [(f, rule(f)) for f in files]


def validate_plan(plan, existing):
    """返回错误列表，空列表表示方案安全。"""
    errors = []
    seen = {}
    lowered = {e.lower() for e in existing}      # Windows 文件名不区分大小写
    for old, new in plan:
        illegal = ILLEGAL & set(new)
        if illegal:
            errors.append(f'{old} -> {new}: 含非法字符 {"".join(sorted(illegal))}')
        if not new.strip():
            errors.append(f'{old}: 新文件名为空')
        if new.lower() in lowered and new.lower() != old.lower():
            errors.append(f'{old} -> {new}: 目标已存在')
        if new in seen:
            errors.append(f'{seen[new]} 与 {old} 都映射到 {new}: 冲突')
        seen[new] = old
    return errors


def apply_plan(folder, plan, dry_run=True):
    """dry_run=True 只打印，False 才真正改。"""
    done = []
    for old, new in plan:
        if old == new:
            continue
        src, dst = Path(folder) / old, Path(folder) / new
        if dry_run:
            done.append(f'[模拟] {old} -> {new}')
        else:
            src.rename(dst)
            done.append(f'[已改] {old} -> {new}')
    return done


def seq_rename(folder, prefix='img_', digits=3, ext_filter=None):
    """最常用的一类：按序号重命名，同时保留后缀。"""
    files = sorted(p for p in Path(folder).iterdir() if p.is_file())
    if ext_filter:
        files = [p for p in files if p.suffix == ext_filter]
    return [(p.name, f'{prefix}{i:0{digits}d}{p.suffix}')
            for i, p in enumerate(files, 1)]


def snake_case_rule(ext='.txt'):
    """把「My File (1).TXT」这类名字统一成「my_file_1.txt」。"""
    def rule(old):
        p = Path(old)
        # 去掉括号里的内容，转小写，非字母数字全替换成下划线
        stem = re.sub(r'[()\[\]]', '', p.stem)
        stem = re.sub(r'[\s_\-]+', '_', stem.strip())
        stem = re.sub(r'[^0-9A-Za-z_\u4e00-\u9fff]', '', stem)
        return stem.strip('_').lower() + p.suffix.lower()
    return rule


def add_date_prefix(rule_date='20261207'):
    """给文件名加日期前缀，方便按时间排序。"""
    return lambda old: f'{rule_date}_{old}'


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as td:
        # 造一批乱名字的文件
        names = ['报告 第一版.txt', 'My File (1).TXT', 'data-2024.csv',
                 'image 01.png', 'notes.md']
        for n in names:
            (Path(td) / n).write_text('x', encoding='utf-8')

        print('=== 目录初态 ===')
        for p in sorted(Path(td).iterdir()):
            print('  ', p.name)
        print()

        print('=== 方案一：统一成 snake_case ===')
        plan = plan_rename([p.name for p in sorted(Path(td).iterdir())], snake_case_rule())
        for old, new in plan:
            mark = '  ' if old != new else '= '
            print(f'  {mark}{old:22} -> {new}')
        errs = validate_plan(plan, [p.name for p in Path(td).iterdir()])
        print('  校验:', errs if errs else '通过，无冲突')
        print()

        print('=== 预演（dry_run）===')
        for line in apply_plan(td, plan, dry_run=True):
            print('  ', line)
        print('  仍未改动，目录还是原样:', sorted(p.name for p in Path(td).iterdir())[0])
        print()

        print('=== 真正执行 ===')
        for line in apply_plan(td, plan, dry_run=False):
            print('  ', line)
        print('  执行后:')
        for p in sorted(Path(td).iterdir()):
            print('   ', p.name)
        print()

        print('=== 方案二：按序号编号（只处理 .txt）===')
        for old, new in seq_rename(td, prefix='doc_', digits=3, ext_filter='.txt'):
            print(f'  {old:22} -> {new}')
        print()

        print('=== 冲突检测演示 ===')
        bad_plan = [('a.txt', 'same.txt'), ('b.txt', 'same.txt')]
        print('  两个文件映射到同一名字:')
        for e in validate_plan(bad_plan, ['a.txt', 'b.txt']):
            print('   ', e)
        print()

        print('  目标已存在:')
        for e in validate_plan([('a.txt', 'b.txt')], ['a.txt', 'b.txt']):
            print('   ', e)
        print()

        print('  含非法字符:')
        for e in validate_plan([('a.txt', 'x:y.txt')], ['a.txt']):
            print('   ', e)
        print()

        print('=== 只改后缀不动名字 ===')
        olds = ['photo.JPEG', 'scan.PNG']
        for old in olds:
            print(f'  {old:12} -> {Path(old).stem.lower() + Path(old).suffix.lower()}')
        print()
        print('  注意 Path("photo.JPEG").stem == "photo"，suffix 保留原大小写')
        print('  实际结果:', Path('photo.JPEG').stem, '|', Path('photo.JPEG').suffix)
