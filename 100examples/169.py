# 题目：简易模板引擎
# 自己动手实现模板渲染，比直接用 string.Template 更能理解原理。
# 支持三种语法：
#   {{ name }}                          变量替换（支持 a.b.c、a[0]、过滤器）
#   {% if cond %}...{% endif %}         条件块
#   {% for x in items %}...{% endfor %} 循环块
#
# 实现思路：先把模板解析成一棵节点树（文本/变量/条件/循环），
# 再递归渲染。这比「先做字符串替换再拼回去」可靠得多——
# 后者一旦涉及嵌套结构就容易乱。

import re
from html import escape

# 用非贪婪匹配，让 \{\{.*?\}\} 不会跨过多个变量
TOKEN_RE = re.compile(r'\{\{\s*(.*?)\s*\}\}|\{%\s*(\w+)(.*?)%\}', re.S)


# ---------- 词法分析：把模板切成 token ----------
def tokenize(text):
    tokens = []
    pos = 0
    for m in TOKEN_RE.finditer(text):
        if m.start() > pos:
            tokens.append(('text', text[pos:m.start()]))
        if m.group(1) is not None:
            tokens.append(('var', m.group(1)))
        else:
            tokens.append(('tag', (m.group(2), m.group(3).strip())))
        pos = m.end()
    if pos < len(text):
        tokens.append(('text', text[pos:]))
    return tokens


# ---------- 语法分析：token 流 -> 节点树 ----------
class Node:
    def __init__(self, kind, **kw):
        self.kind = kind
        self.__dict__.update(kw)


def parse(tokens, i=0, stop=None):
    """返回 (节点列表, 结束位置)。stop 是遇到就停的标签名。"""
    nodes = []
    while i < len(tokens):
        kind, val = tokens[i]
        if kind == 'text':
            nodes.append(Node('text', text=val))
            i += 1
        elif kind == 'var':
            nodes.append(Node('var', expr=val))
            i += 1
        elif kind == 'tag':
            name, arg = val
            if name in ('endif', 'endfor'):
                if name == stop:
                    return nodes, i + 1
                raise SyntaxError(f'多余的 {{% {name} %}}')
            if name == 'if':
                body, i = parse(tokens, i + 1, stop='endif')
                nodes.append(Node('if', expr=arg, body=body))
            elif name == 'for':
                m = re.match(r'(\w+)\s+in\s+(.+)$', arg)
                if not m:
                    raise SyntaxError(f'for 语法错误: {arg}')
                body, i = parse(tokens, i + 1, stop='endfor')
                nodes.append(Node('for', var=m.group(1), src=m.group(2), body=body))
            else:
                raise SyntaxError(f'未知标签: {name}')

    # 走到头了，但还在等结束标签 -> 说明没闭合
    if stop:
        raise SyntaxError(f'缺少 {{% {stop} %}}')
    return nodes, i


# ---------- 表达式求值 ----------
def evaluate(expr, ctx):
    expr = expr.strip()

    # 字面量
    if re.fullmatch(r'-?\d+', expr):
        return int(expr)
    if re.fullmatch(r'-?\d+\.\d+', expr):
        return float(expr)
    if re.fullmatch(r'"(.*)"|\'(.*)\'', expr):
        return expr[1:-1]
    if expr in ('True', 'False', 'None'):
        return {'True': True, 'False': False, 'None': None}[expr]

    # 内置函数
    m = re.fullmatch(r'(len|str|int)\((.+)\)', expr)
    if m:
        fn = {'len': len, 'str': str, 'int': int}[m.group(1)]
        return fn(evaluate(m.group(2), ctx))

    # 路径取值：a.b[0].c
    value = ctx
    for token in re.findall(r'[^.\[\]]+|\[[^\]]+\]', expr):
        if token.startswith('['):
            key = token[1:-1].strip()
            key = int(key) if key.lstrip('-').isdigit() else key.strip('"\'')
            value = value[key]
        else:
            value = value[token]
    return value


def apply_filters(value, filters, autoescape):
    for f in filters:
        f = f.strip()
        if f == 'upper':
            value = str(value).upper()
        elif f == 'lower':
            value = str(value).lower()
        elif f == 'title':
            value = str(value).title()
        elif f == 'escape':
            value = escape(str(value))
        elif f == 'default':
            value = value if value not in (None, '') else '—'
        elif f == 'money':
            value = f'{float(value):,.2f}'
        elif f == 'length':
            value = len(value)
        else:
            raise KeyError(f'未知过滤器: {f}')
    return value


# ---------- 渲染 ----------
def render_nodes(nodes, ctx, autoescape):
    out = []
    for n in nodes:
        if n.kind == 'text':
            out.append(n.text)
        elif n.kind == 'var':
            expr, *filters = n.expr.split('|')
            try:
                v = evaluate(expr, ctx)
            except (KeyError, IndexError, TypeError, AttributeError):
                out.append('{{ ' + n.expr + ' }}')   # 取不到就原样留着，便于排查
                continue
            v = apply_filters(v, filters, autoescape)
            if v is None:
                continue
            s = str(v)
            out.append(escape(s) if autoescape else s)
        elif n.kind == 'if':
            try:
                ok = evaluate(n.expr, ctx)
            except (KeyError, IndexError):
                ok = False
            if ok:
                out.append(render_nodes(n.body, ctx, autoescape))
        elif n.kind == 'for':
            try:
                seq = evaluate(n.src, ctx)
            except (KeyError, TypeError):
                continue
            seq = list(seq)
            for i, item in enumerate(seq):
                sub = dict(ctx)
                if isinstance(item, dict):
                    sub.update(item)
                sub[n.var] = item
                sub['loop'] = {'index': i + 1, 'first': i == 0,
                               'last': i == len(seq) - 1, 'length': len(seq)}
                out.append(render_nodes(n.body, sub, autoescape))
    return ''.join(out)


class Template:
    def __init__(self, text, autoescape=False):
        self.text = text
        self.autoescape = autoescape
        self.nodes, _ = parse(tokenize(text))

    def render(self, ctx=None):
        return render_nodes(self.nodes, ctx or {}, self.autoescape)


if __name__ == '__main__':
    print('=== 1. 基础变量替换 ===')
    t = Template('你好，{{ name }}！你是 {{ role }}。')
    print(' ', t.render({'name': '张三', 'role': '管理员'}))
    print()

    print('=== 2. 嵌套路径与列表下标 ===')
    t = Template('城市 {{ user.city }}，第一个技能 {{ skills[0] }}，共 {{ skills|length }} 个')
    print(' ', t.render({'user': {'city': '宁波'}, 'skills': ['Python', 'SQL', 'Git']}))
    print()

    print('=== 3. 过滤器 ===')
    t = Template('{{ name|upper }} / {{ name|title }} / 金额 {{ price|money }} / 缺失 {{ note|default }}')
    print(' ', t.render({'name': 'hello world', 'price': 12345.6, 'note': None}))
    print()

    print('=== 4. 条件块 ===')
    t = Template('{% if vip %}尊贵的 VIP 用户{% endif %}你好 {{ name }}')
    print('  vip=True :', t.render({'vip': True, 'name': '李四'}))
    print('  vip=False:', t.render({'vip': False, 'name': '李四'}))
    print()

    print('=== 5. 循环块 ===')
    t = Template('{% for item in items %}  - {{ item.name }} x{{ item.qty }} = {{ item.price }}\n{% endfor %}')
    out = t.render({'items': [
        {'name': '键盘', 'qty': 1, 'price': 299},
        {'name': '鼠标', 'qty': 2, 'price': 89},
    ]})
    print(out.rstrip())
    print()

    print('=== 6. 嵌套：循环里带条件 ===')
    t = Template('{% for s in students %}{% if s.pass %}[及格] {{ s.name }} {{ s.score }}\n{% endif %}{% endfor %}')
    out = t.render({'students': [
        {'name': '张三', 'score': 88, 'pass': True},
        {'name': '李四', 'score': 52, 'pass': False},
        {'name': '王五', 'score': 61, 'pass': True},
    ]})
    print(out.rstrip())
    print()

    print('=== 7. loop 变量 ===')
    t = Template('{% for s in list %}{{ loop.index }}. {{ s }}{% if loop.last %} (共 {{ loop.length }} 项){% endif %}\n{% endfor %}')
    print(t.render({'list': ['Python', 'SQL']}).rstrip())
    print()

    print('=== 8. 自动转义（防 XSS）===')
    payload = '<script>alert(1)</script>'
    print('  不转义:', Template('<p>{{ html }}</p>').render({'html': payload}))
    print('  转义后:', Template('<p>{{ html }}</p>', autoescape=True).render({'html': payload}))
    print()

    print('=== 9. 变量缺失 / 标签不配对 ===')
    print('  缺变量:', Template('{{ a }} / {{ b.c }}').render({'a': 'OK', 'b': {}}))
    try:
        Template('{% if x %}没结束')
    except SyntaxError as e:
        print('  缺结束标签:', e)
    print()

    print('=== 10. 生成一段 HTML 报表 ===')
    tpl = Template('''<table>
{% for u in users %}  <tr><td>{{ loop.index }}</td><td>{{ u.name }}</td><td>{{ u.score|money }}</td></tr>
{% endfor %}</table>''')
    print(tpl.render({'users': [
        {'name': '张三', 'score': 88},
        {'name': '李四', 'score': 52.5},
    ]}).rstrip())
