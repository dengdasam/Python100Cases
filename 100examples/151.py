# 题目：JSON 读写
# JSON 是程序间交换数据最通用的格式，Python 的 json 模块就够了，
# 不需要第三方库。关键要记的是几个「不兼容」：
#   - 元组会被读成列表（JSON 没有元组）
#   - 字典的非字符串键会被强制转成字符串
#   - 日期时间不能直接序列化，要自定义 default
#   - NaN / Infinity 不是合法 JSON，但 Python 默认会写出来（allow_nan）
#
# 注意 ensure_ascii=False 才能让中文正常显示，不写成 \uXXXX。

import json
import os
import tempfile
from datetime import datetime, date


class Encoder(json.JSONEncoder):
    """自定义编码器：把日期和 set 转成 JSON 能表达的类型。"""

    def default(self, o):
        if isinstance(o, (datetime, date)):
            return o.isoformat()
        if isinstance(o, set):
            return sorted(o)          # 排序保证输出稳定
        if isinstance(o, bytes):
            return o.decode('utf-8', errors='replace')
        return super().default(o)


def dumps_pretty(obj, **kwargs):
    return json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True, **kwargs)


def safe_loads(text):
    """容错的解析：失败时返回 (None, 错误信息) 而不是抛异常。"""
    try:
        return json.loads(text), None
    except json.JSONDecodeError as e:
        return None, f'{e.msg}（第 {e.lineno} 行第 {e.colno} 列）'


def merge_json(target, patch):
    """深度合并两个字典，patch 里同名的 dict 递归合并，其他直接覆盖。"""
    for k, v in patch.items():
        if isinstance(v, dict) and isinstance(target.get(k), dict):
            merge_json(target[k], v)
        else:
            target[k] = v
    return target


def walk(obj, prefix=''):
    """把嵌套结构拍平成 [(路径, 值)]，方便做 diff 或转成表格。"""
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.extend(walk(v, f'{prefix}.{k}' if prefix else str(k)))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.extend(walk(v, f'{prefix}[{i}]'))
    else:
        out.append((prefix, obj))
    return out


if __name__ == '__main__':
    data = {
        'name': '张三',
        'age': 28,
        'skills': ['Python', 'SQL'],
        'address': {'city': '宁波', 'zip': '315000'},
        'active': True,
        'score': None,
    }

    print('=== 序列化 ===')
    print('紧凑输出:', json.dumps(data, ensure_ascii=False))
    print()
    print('格式化输出:')
    print(dumps_pretty(data))
    print()

    print('=== 类型陷阱 ===')
    # 陷阱 1：整数键会被强制转成字符串
    int_key = {1: '整数键', None: '空键', True: '布尔键'}
    s1 = json.dumps(int_key, ensure_ascii=False)
    print('  原始 {1:..., None:..., True:...}')
    print('  序列化:', s1)
    print('  反序列化:', json.loads(s1), '（键全变成字符串了）')
    print('  注意只剩 2 个键：因为 True == 1，在字典里本来就是同一个槽位')
    print()

    # 陷阱 2：元组做键会直接报错，不是静默转换
    try:
        json.dumps({(1, 2): '元组做键'})
    except TypeError as e:
        print('  元组做键:', e)
    print()

    # 陷阱 3：元组做值会被读成列表
    s3 = json.dumps({'v': (1, 2)}, ensure_ascii=False)
    back = json.loads(s3)
    print('  元组做值:', s3, '-> 读回', back['v'], type(back['v']).__name__)
    print()

    # 陷阱 4：重复键，后者覆盖前者
    print('  重复键 {"a":1,"a":2} 读回:', json.loads('{"a": 1, "a": 2}'))
    print()

    print('=== 日期需要自定义编码器 ===')
    obj = {'when': datetime(2026, 12, 7, 13, 45), 'tags': {'b', 'a', 'c'}}
    try:
        json.dumps(obj)
    except TypeError as e:
        print('  默认编码器报错:', e)
    print('  自定义后:', json.dumps(obj, cls=Encoder, ensure_ascii=False, sort_keys=True))
    print()

    print('=== 容错解析 ===')
    for text in ['{"a": 1}', '{"a": 1,}', 'not json', '']:
        val, err = safe_loads(text)
        print(f'  {text!r:14} -> {"成功 " + repr(val) if err is None else "失败 " + err}')
    print()

    print('=== 深度合并 ===')
    base = {'a': 1, 'b': {'x': 1, 'y': 2}, 'c': [1, 2]}
    patch = {'b': {'y': 20, 'z': 30}, 'c': [9], 'd': 4}
    print('  base :', base)
    print('  patch:', patch)
    print('  合并后:', merge_json(json.loads(json.dumps(base)), patch))
    print()

    print('=== 拍平成路径 ===')
    for path, val in walk(data):
        print(f'  {path:22} = {val!r}')
    print()

    print('=== 文件往返 ===')
    # 用临时文件演示，跑完自动清理，不污染仓库
    with tempfile.TemporaryDirectory() as td:
        path = os.path.join(td, 'data.json')
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        size = os.path.getsize(path)
        with open(path, encoding='utf-8') as f:
            loaded = json.load(f)
        print(f'  写入 {size} 字节，读回一致: {loaded == data}')
        print(f'  首行: {open(path, encoding="utf-8").readline().strip()}')

    print()
    print('=== NaN 不是合法 JSON ===')
    print('  默认行为:', json.dumps({'x': float("nan")}))
    try:
        json.dumps({'x': float('nan')}, allow_nan=False)
    except ValueError as e:
        print('  allow_nan=False:', e)
