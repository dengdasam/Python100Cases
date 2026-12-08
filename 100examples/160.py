# 题目：配置文件读写（INI 格式）
# configparser 适合简单的层级配置：section + key = value。
# 但配置复杂了（嵌套、列表、类型）就该换 TOML / YAML / JSON。
#
# 几个必知点：
#   - 值永远是字符串，取数字要自己转换
#   - getboolean 能识别 yes/no/true/false/1/0/on/off
#   - interpolation 支持 %(key)s 引用同节的其他键，但值里含 % 会报错
#   - 用 `=` 或 `:` 都行，用 `#` 或 `;` 注释都行

import configparser
import os
from pathlib import Path
import tempfile

INI = """# 应用主配置
[app]
name = demo-service
version = 1.2.0
debug = false
workers = 4
; 分号也是注释
log_level = INFO

[server]
host = 127.0.0.1
port = 5432
scheme = postgresql
dbname = appdb
; 用其他键拼出完整地址
url = %(scheme)s://%(host)s:%(port)s/%(dbname)s

[paths]
data_dir = ./data
log_dir = ./logs
"""


def load(text, interpolation=True):
    cp = configparser.ConfigParser(
        interpolation=configparser.BasicInterpolation() if interpolation else None)
    cp.read_string(text)
    return cp


def as_dict(cp):
    """转成普通 dict，方便序列化或传给其他库。"""
    return {s: dict(cp[s]) for s in cp.sections()}


def typed_get(cp, section, key, cast=str, default=None):
    """带类型转换的安全取值，转换失败不抛异常。"""
    if not cp.has_option(section, key):
        return default
    try:
        return cast(cp.get(section, key))
    except (ValueError, TypeError):
        return default


def build_config(td):
    cp = configparser.ConfigParser()
    cp['server'] = {'host': '0.0.0.0', 'port': '8080',
                    'timeout': '30.5', 'enabled': 'yes'}
    cp['features'] = {'cache': 'true', 'rate_limit': '100'}
    path = os.path.join(td, 'config.ini')
    with open(path, 'w', encoding='utf-8') as f:
        cp.write(f)
    return path, cp


def env_overrides(cp, prefix='DEMO_'):
    """常见优先级：环境变量 > 配置文件 > 代码默认值。"""
    merged = as_dict(cp)
    for section in cp.sections():
        for key in cp[section]:
            env_key = f'{prefix}{section.upper()}_{key.upper()}'
            if env_key in os.environ:
                merged[section][key] = os.environ[env_key]
                merged[section][f'_{key}_source'] = 'env'
    return merged


if __name__ == '__main__':
    print('=== 解析结果 ===')
    cp = load(INI)
    print('  节:', cp.sections())
    print()
    for sec in cp.sections():
        print(f'  [{sec}]')
        for k, v in cp[sec].items():
            print(f'    {k:12} = {v}')
    print()

    print('=== 插值生效：url 由同节其他键拼出 ===')
    print(' ', cp['server']['url'])
    print()

    print('=== 值含百分号时必须关掉插值 ===')
    bad = '[t]\npath = 100%%/done\npct = 50%\n'
    try:
        load(bad)['t']['pct']
    except configparser.InterpolationSyntaxError as e:
        print('  开插值时:', e)
    print('  关插值后:', load(bad, interpolation=False)['t']['pct'])
    print('  或者写成 %%, 开插值也能读:', load(bad)['t']['path'])
    print()

    print('=== 类型转换 ===')
    w = typed_get(cp, 'app', 'workers', int)
    print(f'  workers as int : {w!r} ({type(w).__name__})')
    v = typed_get(cp, 'app', 'version')
    print(f'  version as str : {v!r} ({type(v).__name__})')
    print(f'  port    as int : {typed_get(cp, "server", "port", int)!r}')
    print(f'  不存在的键带默认: {typed_get(cp, "app", "missing", str, "default-value")!r}')
    print(f'  非法转换返回默认: {typed_get(cp, "app", "name", int, -1)!r}')
    print()

    print('=== getboolean 能识别的写法 ===')
    for v in ['yes', 'no', 'true', 'False', '1', '0', 'on', 'off']:
        c = configparser.ConfigParser()
        c.read_string(f'[t]\nv = {v}\n')
        print(f'  {v:6} -> {c.getboolean("t", "v")}')
    print()

    print('=== 转成普通字典 ===')
    d = as_dict(cp)
    print('  app 节:', d['app'])
    print('  顶层键:', list(d))
    print()

    with tempfile.TemporaryDirectory() as td:
        print('=== 写盘并读回 ===')
        path, _ = build_config(td)
        text = Path(path).read_text(encoding='utf-8')
        print(f'  写入 {path}，内容:')
        for line in text.strip().splitlines():
            print('    ' + line)
        print()

        back = configparser.ConfigParser()
        back.read(path, encoding='utf-8')
        print('  读回 server.port     :', back.get('server', 'port'))
        print('  读回 server.enabled  :', back.getboolean('server', 'enabled'))
        print('  读回 server.timeout  :', back.getfloat('server', 'timeout'))
        print()

        print('=== 环境变量覆盖 ===')
        os.environ['DEMO_APP_DEBUG'] = 'true'
        os.environ['DEMO_APP_WORKERS'] = '16'
        merged = env_overrides(cp)
        print('  app.debug         =', merged['app']['debug'], '(被环境变量覆盖)')
        print('  app.workers       =', merged['app']['workers'])
        print('  app._debug_source =', merged['app'].get('_debug_source'))
        print('  未设置的键保持原值:', merged['app']['version'])
        del os.environ['DEMO_APP_DEBUG']
        del os.environ['DEMO_APP_WORKERS']
    print()

    print('=== 缺节/缺键的异常行为 ===')
    try:
        cp.get('nope', 'x')
    except configparser.NoSectionError as e:
        print('  缺节:', e)
    try:
        cp.get('app', 'nope')
    except configparser.NoOptionError as e:
        print('  缺键:', e)
    print('  安全写法 fallback:', cp.get('app', 'nope', fallback='默认值'))
    print()

    print('=== 什么时候别用 INI ===')
    for line in ['需要嵌套结构（列表套字典）  -> 用 TOML 或 JSON',
                 '需要多行字符串              -> 用 TOML 的 """ 或 YAML 的 |',
                 '需要保留值类型（数字/布尔） -> 用 TOML（INI 全是字符串）',
                 '层级深、多人协作             -> 用 YAML（注意缩进陷阱）']:
        print('  - ' + line)
