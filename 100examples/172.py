# 题目：URL 解析与编码
# urllib.parse 里六七个函数容易混，按用途记：
#   解析：urlparse（拆成分段）、parse_qs（查询串转字典）
#   构造：urlunparse、urlencode（字典转查询串）
#   编码：quote / unquote（路径、参数值）、quote_plus（表单风格）
#   拼接：urljoin（相对链接转绝对）
#
# 最大坑：quote 与 quote_plus 不同、加号与空格的转换方向不对称。

from urllib.parse import (
    urlparse, urlunparse, parse_qs, parse_qsl, urlencode,
    quote, unquote, quote_plus, unquote_plus, urljoin, urlsplit,
)

URL = ('https://user:pass@shop.example.com:8443/search/items'
       '?q=python+教程&page=2&tags=a&tags=b&sort=-price#results')


def inspect(url):
    p = urlparse(url)
    return {
        'scheme': p.scheme,
        'netloc': p.netloc,
        'username': p.username,
        'password': p.password,
        'hostname': p.hostname,
        'port': p.port,
        'path': p.path,
        'query': p.query,
        'fragment': p.fragment,
    }


def safe_query(url):
    """去掉敏感信息（密码、token）用于日志记录。"""
    p = urlparse(url)
    if not p.query:
        return url
    pairs = parse_qsl(p.query, keep_blank_values=True)
    filtered = [(k, '***' if k.lower() in ('token', 'password', 'key', 'secret') else v)
                for k, v in pairs]
    return urlunparse(p._replace(query=urlencode(filtered)))


def build_url(base, params):
    p = urlparse(base)
    return urlunparse(p._replace(query=urlencode(params)))


def normalize(url):
    """规范化：去默认端口、统一小写 scheme/host、排序查询参数。"""
    p = urlparse(url)
    scheme = p.scheme.lower()
    host = (p.hostname or '').lower()
    port = p.port
    if (scheme == 'http' and port == 80) or (scheme == 'https' and port == 443):
        port = None
    netloc = host + (f':{port}' if port else '')
    if p.username:
        netloc = f'{p.username}@{netloc}'
    pairs = sorted(parse_qsl(p.query, keep_blank_values=True))
    path = p.path or '/'
    return urlunparse((scheme, netloc, path, p.params, urlencode(pairs), p.fragment))


if __name__ == '__main__':
    print('=== 完整 URL 拆解 ===')
    print('  原 URL:')
    print('   ', URL)
    print()
    for k, v in inspect(URL).items():
        print(f'  {k:10}: {v}')
    print()

    print('=== 查询参数转字典 ===')
    q = urlparse(URL).query
    print('  原始 query:', q)
    print('  parse_qs  :', parse_qs(q), '<- 值是列表，因为同名参数可以出现多次')
    print('  parse_qsl :', parse_qsl(q), '<- 保留顺序，适合需要顺序的场景')
    print('  tags 的所有值:', parse_qs(q).get('tags'))
    print()

    print('=== 构造查询串 ===')
    params = {'q': 'python 教程', 'page': 2, 'tags': ['a', 'b'], 'sort': '-price'}
    print('  urlencode 默认:', urlencode(params))
    print('  需要 doseq=True 才能展开列表:', urlencode(params, doseq=True))
    print('  用 quote_via=quote:', urlencode(params, doseq=True, quote_via=quote))
    print()

    print('=== 编码差异（重点）===')
    text = 'python 教程 & more'
    print(f'  原文            : {text}')
    print(f'  quote           : {quote(text)}')
    print(f'  quote(safe="")  : {quote(text, safe="")}')
    print(f'  quote_plus      : {quote_plus(text)}       <- 空格变 +')
    print(f'  unquote         : {unquote(quote(text))}')
    print(f'  unquote_plus    : {unquote_plus(quote_plus(text))}')
    print()
    print('  关键差异：')
    print('   quote 把空格编成 %20，quote_plus 编成 +')
    print('   unquote 不会把 + 还原成空格，unquote_plus 会')
    print('   所以 form 表单要用 quote_plus/unquote_plus 成对使用')
    print()

    print('=== 不对称的坑 ===')
    s = 'a+b c'
    print(f'  原文 {s!r}')
    print(f'  unquote({s!r})      = {unquote(s)!r}   <- + 仍是 +')
    print(f'  unquote_plus({s!r}) = {unquote_plus(s)!r}  <- + 变成空格')
    print()

    print('=== 中文参数往返 ===')
    cn = {'keyword': '宁波 天气', 'city': '浙江省宁波市'}
    enc = urlencode(cn)
    print('  编码:', enc)
    print('  解码:', {k: v[0] for k, v in parse_qs(enc).items()})
    print()

    print('=== urljoin：相对链接转绝对 ===')
    base = 'https://example.com/docs/guide/intro.html'
    for rel in ['setup.html', '../api/index.html', '/root.html',
                '//cdn.example.com/x.js', 'https://other.com/y',
                '?page=2', '#section']:
        print(f'  {rel:26} -> {urljoin(base, rel)}')
    print()

    print('=== 敏感信息脱敏 ===')
    dirty = 'https://api.example.com/v1/data?token=abc123&user=42&password=x'
    print('  原始:', dirty)
    print('  脱敏:', safe_query(dirty))
    print()

    print('=== URL 规范化 ===')
    for u in ['HTTP://Example.COM:80/a?b=2&a=1',
              'https://example.com:443/path',
              'https://Example.com/a/../b']:
        print(f'  {u:38} -> {normalize(u)}')
    print('  注意：/a/../b 不会被解析化简，需要 posixpath.normpath 处理')
    import posixpath
    print('  用 normpath:', posixpath.normpath('/a/../b'))
    print()

    print('=== urlsplit vs urlparse ===')
    u = 'https://example.com/path;params?q=1#f'
    print('  urlparse :', urlparse(u))
    print('  注意 urlparse 有 params（分号后的部分），urlsplit 没有:')
    print('  urlsplit :', urlsplit(u))
    print()

    print('=== 提取域名与路径组件 ===')
    p = urlparse('https://sub.example.co.uk/a/b/c.html')
    print('  hostname:', p.hostname)
    print('  netloc  :', p.netloc)
    print('  path    :', p.path)
    print('  文件名  :', p.path.rsplit('/', 1)[-1])
    print('  目录    :', p.path.rsplit('/', 1)[0])
    print('  顶级域猜测:', '.'.join(p.hostname.split('.')[-2:]))
