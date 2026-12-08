# 题目：命令行待办清单（JSON 持久化）
# 把前面几题串起来：argparse 解析命令 + JSON 存数据 + 增删改查 + 格式化输出。
# 这是「能真正用起来的小工具」的典型结构，所有数据落在单个 JSON 文件里。

import argparse
import json
import os
from datetime import datetime, date
from pathlib import Path

PRIORITY_MARK = {'high': '!!!', 'mid': '!!', 'low': '!'}


class TodoStore:
    def __init__(self, path):
        self.path = Path(path)
        self.items = self._load()

    def _load(self):
        if not self.path.exists():
            return []
        try:
            with open(self.path, encoding='utf-8') as f:
                data = json.load(f)
            return data.get('items', [])
        except (json.JSONDecodeError, OSError):
            return []                  # 文件坏了也不能让工具起不来

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix('.tmp')
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump({'items': self.items}, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self.path)     # 原子替换，避免写一半断电导致文件损坏

    def _next_id(self):
        return max((it['id'] for it in self.items), default=0) + 1

    def add(self, text, priority='mid', due=None):
        item = {
            'id': self._next_id(),
            'text': text,
            'priority': priority,
            'due': due,
            'done': False,
            'created': datetime.now().strftime('%Y-%m-%d %H:%M'),
        }
        self.items.append(item)
        self.save()
        return item

    def complete(self, tid):
        for it in self.items:
            if it['id'] == tid:
                it['done'] = True
                it['finished'] = datetime.now().strftime('%Y-%m-%d %H:%M')
                self.save()
                return it
        return None

    def remove(self, tid):
        before = len(self.items)
        self.items = [it for it in self.items if it['id'] != tid]
        if len(self.items) != before:
            self.save()
            return True
        return False

    def pending(self):
        return [it for it in self.items if not it['done']]

    def overdue(self, today=None):
        today = today or date.today().isoformat()
        return [it for it in self.pending()
                if it['due'] and it['due'] < today]

    def sorted_pending(self):
        """按优先级降序，再按截止日期升序（无日期的排最后）。"""
        order = {'high': 0, 'mid': 1, 'low': 2}
        return sorted(self.pending(),
                      key=lambda it: (order[it['priority']], it['due'] or '9999-99-99'))

    def stats(self):
        total = len(self.items)
        done = sum(1 for it in self.items if it['done'])
        return {'总数': total, '已完成': done, '未完成': total - done,
                '完成率': f'{done / total:.0%}' if total else '0%'}


def render(items, today=None, show_done=False):
    """固定列宽渲染，中文按显示宽度对齐（简单处理：汉字算 2 宽）。"""
    today = today or date.today().isoformat()

    def width(s):
        return sum(2 if ord(ch) > 127 else 1 for ch in s)

    def pad(s, target):
        return s + ' ' * max(0, target - width(s))

    if not items:
        return ['  (空)']
    lines = []
    for it in items:
        mark = '[x]' if it['done'] else '[ ]'
        pri = PRIORITY_MARK.get(it['priority'], '')
        if it['done'] and not show_done:
            continue
        # 逾期标记
        flag = ''
        if it['due'] and not it['done'] and it['due'] < today:
            flag = ' << 逾期'
        text = it['text']
        if it['done']:
            text = text + ' (已完成)'
        lines.append(f'  {mark} #{it["id"]:<2} {pad(pri, 4)}'
                     f'{pad(it["due"] or "-", 11)} {text}{flag}')
    return lines or ['  (空)']


def build_parser():
    p = argparse.ArgumentParser(prog='todo', description='命令行待办清单')
    p.add_argument('--file', default='todo.json', help='数据文件路径')
    sub = p.add_subparsers(dest='cmd', required=True)

    a = sub.add_parser('add', help='新增待办')
    a.add_argument('text', help='待办内容')
    a.add_argument('-p', '--priority', choices=['high', 'mid', 'low'], default='mid')
    a.add_argument('-d', '--due', help='截止日期 YYYY-MM-DD')

    d = sub.add_parser('done', help='标记完成')
    d.add_argument('id', type=int)

    r = sub.add_parser('rm', help='删除')
    r.add_argument('id', type=int)

    sub.add_parser('list', help='列出未完成')
    sub.add_parser('all', help='列出全部')
    sub.add_parser('overdue', help='只列逾期的')
    sub.add_parser('stats', help='统计')
    return p


def run(argv, store_path=None):
    """返回要打印的行，方便测试时不真实写文件。"""
    parser = build_parser()
    argv = list(argv)
    if store_path and '--file' not in argv:
        argv = ['--file', str(store_path)] + argv
    args = parser.parse_args(argv)
    store = TodoStore(args.file)
    out = []

    if args.cmd == 'add':
        it = store.add(args.text, args.priority, args.due)
        out.append(f'  已添加 #{it["id"]}: {it["text"]}')
    elif args.cmd == 'done':
        it = store.complete(args.id)
        out.append(f'  已完成 #{it["id"]}: {it["text"]}' if it else f'  未找到 #{args.id}')
    elif args.cmd == 'rm':
        out.append(f'  已删除 #{args.id}' if store.remove(args.id) else f'  未找到 #{args.id}')
    elif args.cmd == 'list':
        out.append(f'  待办 {len(store.pending())} 项:')
        out.extend(render(store.sorted_pending()))
    elif args.cmd == 'all':
        out.append(f'  全部 {len(store.items)} 项:')
        out.extend(render(store.items, show_done=True))
    elif args.cmd == 'overdue':
        od = store.overdue()
        out.append(f'  逾期 {len(od)} 项:')
        out.extend(render(od))
    elif args.cmd == 'stats':
        for k, v in store.stats().items():
            out.append(f'  {k:6}: {v}')
    return out


if __name__ == '__main__':
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        db = Path(td) / 'todo.json'

        print('=== 依次执行命令 ===')
        commands = [
            ['add', '写 Python100Cases 第 163 题', '-p', 'high', '-d', '2026-12-10'],
            ['add', '整理 docs 目录章节', '-p', 'mid', '-d', '2026-12-15'],
            ['add', '补充测试基线', '-p', 'high', '-d', '2026-12-05'],
            ['add', '写 README 索引表', '-p', 'low'],
            ['add', '检查 tkinter 降级逻辑', '-p', 'mid', '-d', '2026-12-01'],
        ]
        for cmd in commands:
            print(f'  $ todo {" ".join(cmd)}')
            for line in run(cmd, db):
                print(line)
        print()

        print('=== list（按优先级 + 截止日期排序）===')
        for line in run(['list'], db):
            print(line)
        print()

        print('=== 标记 #3 完成 ===')
        for line in run(['done', '3'], db):
            print(line)
        print()

        print('=== all（含已完成）===')
        for line in run(['all'], db):
            print(line)
        print()

        print('=== overdue（对照今天）===')
        for line in run(['overdue'], db):
            print(line)
        print()

        print('=== stats ===')
        for line in run(['stats'], db):
            print(line)
        print()

        print('=== rm #4 ===')
        for line in run(['rm', '4'], db):
            print(line)
        for line in run(['rm', '999'], db):
            print(line)
        print()

        print('=== JSON 文件内容（前 20 行）===')
        text = db.read_text(encoding='utf-8')
        for line in text.splitlines()[:20]:
            print('  ' + line)
        print()

        print('=== 幂等性检查 ===')
        print('  删除不存在的 id 不会改文件:', run(['rm', '999'], db)[0])
        print('  完成后再次完成同一 id:')
        for line in run(['done', '3'], db):
            print('   ', line.strip())
