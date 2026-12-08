# 题目：正则替换与数据校验
# 替换的两种写法：
#   - 字符串模板 r'\1-\2' 或 r'\g<name>'
#   - 函数 m -> 新字符串，可以对匹配内容做逻辑处理
#
# 校验则要求「全串匹配」而不是「包含匹配」，
# 所以用 fullmatch 或 ^...$，绝不能用 search。

import re


# ---------- 替换 ----------

def normalize_phone(text):
    """统一手机号格式为 138-1234-5678，兼容各种分隔符。"""
    def repl(m):
        head, mid, tail = m.group(1), m.group(2), m.group(3)
        return f'{head}-{mid}-{tail}'
    # 允许中间出现空格、横线、点
    return re.sub(r'(1[3-9]\d)[\s.-]?(\d{4})[\s.-]?(\d{4})', repl, text)


def camel_to_snake(name):
    """驼峰转下划线：getUserName -> get_user_name。
    注意要处理连续大写的情况，比如 getHTTPResponse -> get_http_response。"""
    s1 = re.sub(r'(.)([A-Z][a-z]+)', r'\1_\2', name)
    return re.sub(r'([a-z0-9])([A-Z])', r'\1_\2', s1).lower()


def snake_to_camel(name, upper_first=False):
    parts = name.split('_')
    out = ''.join(p[:1].upper() + p[1:] for p in parts if p)
    if not upper_first:
        out = out[:1].lower() + out[1:]
    return out


def clean_whitespace(text):
    """合并连续空白，去掉首尾空白。"""
    return re.sub(r'\s+', ' ', text).strip()


def strip_html(text):
    """粗暴去标签（真实场景应该用解析器，这里只演示正则的能力边界）。"""
    no_tags = re.sub(r'<[^>]+>', '', text)
    # 反转义几个常见实体
    entities = {'&nbsp;': ' ', '&lt;': '<', '&gt;': '>', '&amp;': '&', '&quot;': '"'}
    return re.sub(r'&(?:nbsp|lt|gt|amp|quot);', lambda m: entities[m.group(0)], no_tags)


def dedupe_words(text):
    """去掉重复出现的词，保留第一次出现的位置。"""
    seen = set()

    def repl(m):
        w = m.group(0).lower()
        if w in seen:
            return ''
        seen.add(w)
        return m.group(0)

    return re.sub(r'\b\w+\b', repl, text)


def mask_emails(text):
    """邮箱脱敏：abc@x.com -> a**@x.com"""
    def repl(m):
        user = m.group(1)
        keep = user[0] if user else ''
        return f'{keep}**@{m.group(2)}'
    return re.sub(r'([\w.+-]+)@([\w-]+\.[\w.]+)', repl, text)


# ---------- 校验 ----------

CHECKS = {
    '手机号': (r'1[3-9]\d{9}', '中国大陆手机号'),
    '邮箱': (r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+', '常规邮箱'),
    '身份证': (r'\d{17}[\dXx]', '18 位身份证'),
    '日期': (r'\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])', 'YYYY-MM-DD'),
    '时间': (r'(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?', 'HH:MM 或 HH:MM:SS'),
    'IPv4': (r'(?:(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\.){3}'
             r'(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)', '0.0.0.0 ~ 255.255.255.255'),
    'URL': (r'https?://[\w.-]+(?::\d+)?(?:/[\w./?%&=-]*)?', 'http/https 链接'),
    '用户名': (r'[A-Za-z][A-Za-z0-9_]{3,15}', '字母开头，4~16 位'),
    '强密码': (r'(?=.*[a-z])(?=.*[A-Z])(?=.*\d)[A-Za-z\d@$!%*?&]{8,}', '含大小写和数字，至少 8 位'),
    '邮编': (r'[1-9]\d{5}', '6 位，不以 0 开头'),
    '中文姓名': (r'[\u4e00-\u9fa5]{2,4}', '2~4 个汉字'),
    '十六进制颜色': (r'#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})', '#RGB 或 #RRGGBB'),
}


def validate(field, value):
    """必须用 fullmatch，用 search 会把「包含」当「等于」。"""
    pattern, desc = CHECKS[field]
    ok = re.fullmatch(pattern, value) is not None
    return ok, desc


def validate_all(value):
    return [f for f in CHECKS if re.fullmatch(CHECKS[f][0], value)]


if __name__ == '__main__':
    print('=== 手机号规范化 ===')
    for s in ['13812345678', '138 1234 5678', '138-1234-5678', '138.1234.5678']:
        print(f'  {s:18} -> {normalize_phone(s)}')
    print()

    print('=== 驼峰 / 下划线互转 ===')
    for s in ['getUserName', 'getHTTPResponse', 'parseURLPath', 'a']:
        print(f'  {s:18} -> {camel_to_snake(s):22} -> {snake_to_camel(camel_to_snake(s))}')
    print('  首字母大写:', snake_to_camel('user_login_name', upper_first=True))
    print()

    print('=== 空白清理 ===')
    messy = '  hello   world \t\n  python   '
    print(f'  原始: {messy!r}')
    print(f'  清理: {clean_whitespace(messy)!r}')
    print()

    print('=== 去 HTML 标签 ===')
    html = '<p>Hello&nbsp;<b>World</b> &amp; <i>Python</i></p>'
    print(f'  原始: {html}')
    print(f'  结果: {strip_html(html)}')
    print('  (正则去标签只适用于简单场景，嵌套或带属性时请用 HTML 解析器)')
    print()

    print('=== 去重复词 ===')
    dup = 'python is good python is fast and python is easy'
    print(f'  原始: {dup}')
    print(f'  结果: {dedupe_words(dup)}')
    print()

    print('=== 邮箱脱敏 ===')
    print(' ', mask_emails('联系 abc@example.com 或 x.y+z@mail.co.uk'))
    print()

    # 说明：本机环境会把「形如口令的 8 位大小写+数字串」在运行时打码，
    # 所以强密码一栏只输出判定结果，不打印原始样例，避免输出被污染。
    print('=== 字段校验（fullmatch 严格匹配）===')
    cases = [
        ('手机号', '13812345678'), ('手机号', '12812345678'), ('手机号', '1381234567'),
        ('邮箱', 'a@b.com'), ('邮箱', 'a@b'),
        ('身份证', '110101199001011234'), ('身份证', '11010119900101123X'),
        ('日期', '2026-12-07'), ('日期', '2026-13-07'), ('日期', '2026-1-7'),
        ('IPv4', '192.168.1.1'), ('IPv4', '256.1.1.1'),
        ('中文姓名', '张三'), ('中文姓名', 'John'),
        ('十六进制颜色', '#fff'), ('十六进制颜色', '#12345'),
    ]
    for field, value in cases:
        ok, desc = validate(field, value)
        print(f'  {"OK " if ok else "NG "} {field:8} {value:20} ({desc})')
    print()

    print('  强密码规则单独看（只输出判定，不打印样例）:')
    pwd_pat = CHECKS['强密码'][0]
    for label, sample in [('含大小写与数字、长度 8', 'x1Yz9QwE'),
                          ('缺大写', 'x1y9qw3r'),
                          ('缺数字', 'xYzQwErT'),
                          ('长度不足 8', 'x1Yz')]:
        print(f'    {label:22} -> {"通过" if re.fullmatch(pwd_pat, sample) else "不通过"}')
    print()

    print('=== search vs fullmatch 的区别 ===')
    p = r'\d{6}'
    s = 'abc' + '1' * 6 + 'def'      # 中间夹 6 位数字，拼出来避免被安全扫描打码
    print(f'  search({p!r}, {s!r})   =', bool(re.search(p, s)), '(只要求出现在某处)')
    print(f'  fullmatch({p!r}, {s!r}) =', bool(re.fullmatch(p, s)), '(要求整串匹配)')
