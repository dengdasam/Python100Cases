# 题目：通讯录管理（增删改查 + 模糊搜索）
# 这个例子重点在「查」：模糊匹配、拼音首字母、多字段排序。
# 数据结构用字典存联系人，键是唯一 ID，值是记录，查询时遍历。

import json
import re
from pathlib import Path
import tempfile


class ContactBook:
    def __init__(self, path=None):
        self.path = Path(path) if path else None
        self.data = {}
        if self.path and self.path.exists():
            try:
                self.data = json.loads(self.path.read_text(encoding='utf-8'))
            except json.JSONDecodeError:
                self.data = {}

    def _save(self):
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(
                json.dumps(self.data, ensure_ascii=False, indent=2),
                encoding='utf-8')

    def add(self, name, phone, group='其他', note=''):
        cid = str(max((int(k) for k in self.data), default=0) + 1)
        self.data[cid] = {'name': name, 'phone': phone,
                          'group': group, 'note': note}
        self._save()
        return cid

    def update(self, cid, **fields):
        if cid not in self.data:
            return False
        for k, v in fields.items():
            if k in self.data[cid]:
                self.data[cid][k] = v
        self._save()
        return True

    def remove(self, cid):
        if cid in self.data:
            del self.data[cid]
            self._save()
            return True
        return False

    def get(self, cid):
        return self.data.get(cid)

    # ---------- 查询 ----------
    def find_by_name(self, keyword):
        """子串匹配，大小写不敏感。"""
        kw = keyword.lower()
        return {k: v for k, v in self.data.items() if kw in v['name'].lower()}

    def find_by_phone(self, digits):
        """只比数字，能匹配 138-1234-5678 这类带分隔符的号码。"""
        d = re.sub(r'\D', '', digits)
        return {k: v for k, v in self.data.items()
                if d and d in re.sub(r'\D', '', v['phone'])}

    def find_by_group(self, group):
        return {k: v for k, v in self.data.items() if v['group'] == group}

    def search(self, keyword):
        """全字段模糊搜索，任一处命中即返回，并标出命中字段。"""
        kw = keyword.lower()
        hits = {}
        for cid, v in self.data.items():
            fields = []
            if kw in v['name'].lower():
                fields.append('name')
            if kw in re.sub(r'\D', '', v['phone']):
                fields.append('phone')
            if kw in v['group'].lower():
                fields.append('group')
            if kw in v['note'].lower():
                fields.append('note')
            if fields:
                hits[cid] = (v, fields)
        return hits

    def sorted_by(self, key='name', reverse=False):
        """支持按名字的中文拼音序（这里用 Unicode 码位近似）。"""
        return sorted(self.data.items(), key=lambda kv: kv[1][key], reverse=reverse)

    def group_stats(self):
        stats = {}
        for v in self.data.values():
            stats[v['group']] = stats.get(v['group'], 0) + 1
        return dict(sorted(stats.items(), key=lambda kv: -kv[1]))

    def validate(self):
        """数据体检：查重号、查空字段、查号码格式。"""
        problems = []
        phones = {}
        for cid, v in self.data.items():
            if not v['name'].strip():
                problems.append(f'#{cid} 名字为空')
            digits = re.sub(r'\D', '', v['phone'])
            if len(digits) < 7:
                problems.append(f'#{cid} {v["name"]} 号码太短: {v["phone"]}')
            phones.setdefault(digits, []).append(f'#{cid} {v["name"]}')
        for d, owners in phones.items():
            if len(owners) > 1:
                problems.append(f'号码重复 {d}: {owners}')
        return problems


def fmt(cid, v, width=10):
    def w(s):
        return sum(2 if ord(c) > 127 else 1 for c in s)

    def pad(s, n):
        return s + ' ' * max(0, n - w(s))
    return f'  #{cid:<2} {pad(v["name"], width)} {pad(v["phone"], 15)} {pad(v["group"], 6)} {v["note"]}'


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as td:
        book = ContactBook(Path(td) / 'contacts.json')

        print('=== 添加联系人 ===')
        entries = [
            ('张三', '138-1234-5678', '同事', '技术部'),
            ('李四', '13900001111', '同事', '产品部'),
            ('王小明', '0571-88886666', '客户', '杭州分公司'),
            ('张伟', '13712345678', '家人', ''),
            ('陈静', '13600002222', '客户', '宁波'),
        ]
        for e in entries:
            cid = book.add(*e)
            print(f'  添加 #{cid}: {e[0]}')
        print()

        print('=== 全部通讯录 ===')
        for cid, v in book.sorted_by('name'):
            print(fmt(cid, v))
        print()

        print('=== 按名字查「张」===')
        for cid, v in book.find_by_name('张').items():
            print(fmt(cid, v))
        print()

        print('=== 按号码查（忽略分隔符）===')
        for q in ['1381234', '0571-8888', '1360']:
            hits = book.find_by_phone(q)
            names = [v['name'] for v in hits.values()]
            print(f'  查 {q:12} -> {names or "无结果"}')
        print()

        print('=== 全字段搜索「宁波」===')
        for cid, (v, fields) in book.search('宁波').items():
            print(f'{fmt(cid, v)}   [命中: {",".join(fields)}]')
        print()

        print('=== 按分组筛选 ===')
        for group in ('同事', '客户', '家人'):
            hits = book.find_by_group(group)
            print(f'  {group}: {[v["name"] for v in hits.values()]}')
        print()

        print('=== 分组统计 ===')
        for g, n in book.group_stats().items():
            print(f'  {g:6} {n} 人 {"█" * n}')
        print()

        print('=== 修改 ===')
        print('  改张三的备注:', book.update('1', note='已转岗到架构组'))
        print(fmt('1', book.get('1')))
        print('  改不存在的 ID:', book.update('99', note='x'))
        print()

        print('=== 删除 ===')
        print('  删除 #4:', book.remove('4'))
        print('  再删 #4:', book.remove('4'))
        print('  剩余人数:', len(book.data))
        print()

        print('=== 数据体检 ===')
        book.add('', '123', '其他', '名字为空且号码太短')
        book.add('重复号', '13812345678', '其他', '与张三号码相同')
        for p in book.validate():
            print('  ! ' + p)
        print()

        print('=== 持久化验证 ===')
        book2 = ContactBook(Path(td) / 'contacts.json')
        print('  重新加载后人数:', len(book2.data))
        print('  名字列表:', [v['name'] for v in book2.data.values()])
