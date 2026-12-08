# 题目：文件压缩与解压
# 标准库覆盖四种主流格式：
#   zlib       单文件，最底层，很多格式内部都用它
#   gzip       单文件 + 头信息（含文件名、时间），Unix 上 .gz
#   zip        多文件归档，Windows 最通用
#   tar + gz   多文件归档，Linux 上最通用，能保留权限与符号链接
#   bz2/lzma   压缩率更高，速度更慢
#
# 安全提醒：解压外部 zip 必须防「Zip Slip」（路径穿越攻击）。

import bz2
import gzip
import io
import lzma
import os
from pathlib import Path
import shutil
import tarfile
import tempfile
import zipfile
import zlib


def zlib_demo(data):
    """最低层的压缩，没有文件头，适合压缩小块内存数据。"""
    level_9 = zlib.compress(data, 9)
    level_1 = zlib.compress(data, 1)
    return {
        '原始': len(data),
        'level=1': len(level_1),
        'level=9': len(level_9),
        '解压正确': zlib.decompress(level_9) == data,
    }


def gzip_roundtrip(path, data):
    with gzip.open(path, 'wb') as f:
        f.write(data)
    with gzip.open(path, 'rb') as f:
        return f.read(), os.path.getsize(path)


def make_text(paragraphs=200):
    """造一段有重复性的文本，压缩才有效果。"""
    base = ('Python 的标准库覆盖了日常开发的绝大多数场景，'
            '学会用标准库能少装很多第三方包。')
    return '\n'.join(f'第{i}段：{base}' for i in range(paragraphs)).encode('utf-8')


def safe_extract(zf, dest):
    """防 Zip Slip：解压前检查每个成员的真实落点是否在目标目录内。"""
    dest = Path(dest).resolve()
    extracted, blocked = [], []
    for name in zf.namelist():
        target = (dest / name).resolve()
        # 关键：target 必须真的是 dest 的子路径
        if not str(target).startswith(str(dest) + os.sep) and target != dest:
            blocked.append(name)
            continue
        zf.extract(name, dest)
        extracted.append(name)
    return extracted, blocked


if __name__ == '__main__':
    data = make_text()
    print(f'=== 测试数据 ===')
    print(f'  {len(data)} 字节纯文本，内容高度重复')
    print()

    print('=== zlib（内存压缩，无文件头）===')
    for k, v in zlib_demo(data).items():
        print(f'  {k:10}: {v}')
    print()

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)

        print('=== gzip（单文件）===')
        out, size = gzip_roundtrip(td / 'a.txt.gz', data)
        print(f'  原始 {len(data)} 字节 -> gz {size} 字节，压缩率 {size / len(data):.1%}')
        print(f'  解压后与原文一致: {out == data}')
        print()

        print('=== 四种算法对比（同一份数据）===')
        results = {}
        results['zlib-9'] = len(zlib.compress(data, 9))
        results['gzip'] = len(gzip.compress(data))
        results['bz2'] = len(bz2.compress(data, 9))
        results['lzma'] = len(lzma.compress(data))
        base = len(data)
        for name, size in sorted(results.items(), key=lambda kv: kv[1]):
            print(f'  {name:8} {size:7} 字节  压缩率 {size / base:6.2%}')
        print('  bz2/lzma 压得更狠，但压缩/解压更慢，适合一次性归档')
        print()

        # 验证 bz2 / lzma 往返正确
        print('  往返校验:')
        print('    bz2 :', bz2.decompress(bz2.compress(data)) == data)
        print('    lzma:', lzma.decompress(lzma.compress(data)) == data)
        print()

        print('=== zip（多文件归档）===')
        # 造几个文件
        src = td / 'src'
        src.mkdir()
        (src / 'readme.md').write_text('# 说明\n内容', encoding='utf-8')
        (src / 'main.py').write_text('print("hi")\n', encoding='utf-8')
        (src / 'data.csv').write_text('a,b\n1,2\n', encoding='utf-8')
        (src / 'sub').mkdir()
        (src / 'sub' / 'deep.txt').write_text('深一层', encoding='utf-8')

        zpath = td / 'archive.zip'
        with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as zf:
            for p in sorted(src.rglob('*')):
                if p.is_file():
                    # arcname 用相对路径，避免把绝对路径打进包里
                    zf.write(p, arcname=p.relative_to(src))
        print(f'  生成 {zpath.stat().st_size} 字节')
        print('  成员列表:')
        with zipfile.ZipFile(zpath) as zf:
            for info in zf.infolist():
                print(f'    {info.filename:16} {info.file_size:5} -> {info.compress_size:4} 字节  '
                      f'压缩方式={info.compress_type}')
            print('  测试完整性:', zf.testzip() or 'OK（无损坏）')

        print()
        print('  解压到新目录:')
        dest = td / 'out'
        with zipfile.ZipFile(zpath) as zf:
            names, blocked = safe_extract(zf, dest)
        for n in names:
            print('    ' + n)
        print('  文件内容抽查:', (dest / 'sub' / 'deep.txt').read_text(encoding='utf-8'))
        print()

        print('=== 防 Zip Slip 攻击 ===')
        evil = td / 'evil.zip'
        with zipfile.ZipFile(evil, 'w') as zf:
            zf.writestr('../../etc/passwd', 'fake')
            zf.writestr('normal.txt', 'ok')
        with zipfile.ZipFile(evil) as zf:
            names, blocked = safe_extract(zf, td / 'evildest')
        print('  允许解压:', names)
        print('  已拦截  :', blocked, '<- 试图写到目标目录之外')
        print('  不加检查的话 extractall() 会直接写到 ../../ 位置，非常危险')
        print()

        print('=== tar.gz（保留权限，Linux 首选）===')
        tpath = td / 'archive.tar.gz'
        with tarfile.open(tpath, 'w:gz') as tf:
            tf.add(src, arcname='project')
        print(f'  大小 {tpath.stat().st_size} 字节')
        with tarfile.open(tpath, 'r:gz') as tf:
            print('  成员:')
            for m in tf.getmembers():
                kind = '目录' if m.isdir() else '文件'
                print(f'    {m.name:24} {kind} {m.size:5} 字节  mode={oct(m.mode)}')
        print()

        print('=== 直接压缩字符串（不落盘）===')
        buf = io.BytesIO()
        with gzip.GzipFile(fileobj=buf, mode='wb') as f:
            f.write(data)
        blob = buf.getvalue()
        print(f'  原文 {len(data)} 字节 -> 内存中的 gz {len(blob)} 字节')
        with gzip.GzipFile(fileobj=io.BytesIO(blob), mode='rb') as f:
            print('  从内存解压回来一致:', f.read() == data)
        print()

        print('=== 增量压缩（流式处理大文件）===')
        comp = zlib.compressobj(9)
        chunks = [comp.compress(data[i:i + 1000]) for i in range(0, len(data), 1000)]
        chunks.append(comp.flush())
        streamed = b''.join(chunks)
        print(f'  分块压缩后 {len(streamed)} 字节（与一次性压缩结果相同: {streamed == zlib.compress(data, 9)}）')
        print('  适合处理比内存还大的文件')

    print()
    print('=== 格式选择建议 ===')
    for scene, fmt in [
        ('单文件、Unix 环境      ', 'gzip'),
        ('跨平台、Windows 用户   ', 'zip'),
        ('保留权限/软链接、部署包', 'tar.gz'),
        ('追求最小体积、不在意速度', 'tar.xz 或 tar.bz2'),
        ('内存中临时压缩          ', 'zlib 或 lzma'),
        ('日志轮转                ', 'gzip（logging.handlers 内置支持）'),
    ]:
        print(f'  {scene} -> {fmt}')
