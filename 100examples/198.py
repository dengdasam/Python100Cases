# -*- coding: utf-8 -*-
"""198. struct 二进制打包

知识点：
  1. struct.pack / unpack 在 Python 值与字节串之间转换
  2. 格式符速查：b/B/h/H/i/I/q/Q/f/d/s
  3. 字节序前缀：< 小端 / > 大端 / ! 网络序 / = 本机序
  4. 二进制文件格式（BMP/PNG 文件头、自定义协议包）解析
  5. 定长 vs 变长字符串、对齐与 padding
  6. int.from_bytes 与 struct 的取舍
"""

import struct
import binascii


# ------------------------------------------------------------ 基础打包
def demo_basic():
    # 格式符对照
    table = [
        ('b', '1 字节有符号', -128, 127),
        ('B', '1 字节无符号', 0, 255),
        ('h', '2 字节有符号', -32768, 32767),
        ('H', '2 字节无符号', 0, 65535),
        ('i', '4 字节有符号', -2147483648, 2147483647),
        ('I', '4 字节无符号', 0, 4294967295),
        ('q', '8 字节有符号', -2**63, 2**63 - 1),
        ('Q', '8 字节无符号', 0, 2**64 - 1),
    ]
    print(f'  {"符":<3} {"含义":<16} {"大小":<4} 范围')
    for code, desc, lo, hi in table:
        size = struct.calcsize(code)
        print(f'  {code:<3} {desc:<16} {size:<4} {lo} ~ {hi}')

    print('  浮点：')
    for code, desc in [('f', '单精度 float32'), ('d', '双精度 float64')]:
        print(f'    {code}  {desc:<16} {struct.calcsize(code)} 字节')

    # 打包
    data = struct.pack('<i', 12345)
    print('  pack("<i", 12345) =', data, '→ hex', binascii.hexlify(data).decode())
    print('  unpack          =', struct.unpack('<i', data))

    # 多值一起打包
    pkt = struct.pack('<i2sH', 1000, b'ab', 65535)
    print('  pack("<i2sH", 1000, b"ab", 65535) =', pkt,
          ' 长度', len(pkt))
    print('  unpack 回来     =', struct.unpack('<i2sH', pkt))

    # 溢出会报错
    try:
        struct.pack('<B', 256)
    except struct.error as e:
        print('  打包 256 到 1 字节无符号 →', e)


# ------------------------------------------------------------ 字节序
def demo_endian():
    v = 0x12345678
    little = struct.pack('<I', v)
    big = struct.pack('>I', v)
    print(f'  值 0x{v:X}')
    print('  小端 <I  ', binascii.hexlify(little).decode(),
          '← 低位字节在前')
    print('  大端 >I  ', binascii.hexlify(big).decode(),
          '← 高位字节在前（网络序）')
    print('  网络序 !I', binascii.hexlify(struct.pack('!I', v)).decode(),
          '（与 > 相同）')
    print('  本机序 =I', binascii.hexlify(struct.pack('=I', v)).decode(),
          '（依赖运行平台）')
    print('  不写前缀 @', binascii.hexlify(struct.pack('I', v)).decode(),
          '（默认 = 本机序，且有对齐）')

    # 读同一个字节串，不同字节序得到不同值
    raw = b'\x12\x34\x56\x78'
    print('  原始字节', binascii.hexlify(raw).decode())
    print('    按小端读', struct.unpack('<I', raw)[0], f'= 0x{struct.unpack("<I", raw)[0]:X}')
    print('    按大端读', struct.unpack('>I', raw)[0], f'= 0x{struct.unpack(">I", raw)[0]:X}')
    print('  → 解析二进制文件前必须先确认它的字节序约定')


def demo_size_vs_calcsize():
    """@ 本机序会插入对齐填充，标准模式 <>! 不会。"""
    print('  calcsize 对比（i c i → 两处可能填充）：')
    for fmt in ['@ici', '<ici', '>ici', '=ici', '!ici']:
        print(f'    {fmt:<6} calcsize = {struct.calcsize(fmt)}')
    print('  结论：')
    print('    @  本机序 + 本机对齐 → 会插入 padding（默认就是这个！）')
    print('    =  本机序，但紧凑排列，不加 padding')
    print('    <  小端紧凑；>  大端紧凑；!  网络序（等同 >）')
    print('  → 解析固定格式的二进制协议时，一律用 < 或 > 显式指定字节序')

    packed = struct.pack('@ici', 1, b'x', 2)
    tight = struct.pack('<ici', 1, b'x', 2)
    print('  实际打包对比：')
    print('    @ici 长度', len(packed), 'hex', binascii.hexlify(packed).decode(),
          '← 3 个字节的填充')
    print('    <ici 长度', len(tight), 'hex', binascii.hexlify(tight).decode(),
          '← 紧凑')


# ---------------------------------------------------------- 字符串处理
def demo_string():
    s = b'hello'
    print('  定长字符串 5s  ', struct.pack('<5s', s))
    print('  unpack 回来    ', struct.unpack('<5s', s))

    # 定长字段带 \x00 填充：unpack 后要 strip
    padded = struct.pack('<10s', b'abc')
    print('  10s 存 "abc"   ', padded, '（自动补 \\x00）')
    raw = struct.unpack('<10s', padded)[0]
    print('  unpack 得到    ', raw, ' 长度', len(raw))
    print('  需要 strip 掉  ', raw.rstrip(b'\x00'))

    # 变长字符串：先存长度再存内容
    def pack_str(s: bytes) -> bytes:
        return struct.pack('<H', len(s)) + s

    def unpack_str(data: bytes):
        n = struct.unpack_from('<H', data, 0)[0]
        return data[2:2 + n], data[2 + n:]

    payload = pack_str('你好世界'.encode('utf-8'))
    print('  变长字符串包   ', payload, ' 长度', len(payload))
    content, rest = unpack_str(payload)
    print('  解出           ', content.decode('utf-8'), ' 剩余', rest)
    print('  → 这是绝大多数二进制协议/TLV 格式的基本做法')


# ------------------------------------------------------- 真实文件头解析
def demo_file_header():
    """解析常见文件格式的魔数（magic number）。"""
    # 构造一个最小 BMP 文件头（14 字节文件头 + 40 字节信息头）
    bmp_header = struct.pack('<2sIHHI',
                             b'BM',        # 魔数
                             54,           # 文件大小
                             0,            # 保留
                             0,            # 保留
                             54)           # 像素数据偏移
    bmp_info = struct.pack('<IiiHHIIiiII',
                           40,      # 信息头大小
                           2,       # 宽
                           2,       # 高
                           1,       # 平面数
                           24,      # 位深
                           0,       # 压缩方式
                           16,      # 图像数据大小
                           2835, 2835,
                           0, 0)
    data = bmp_header + bmp_info

    print('  构造的 BMP 头，共', len(data), '字节')
    magic, size, r1, r2, offset = struct.unpack_from('<2sIHHI', data, 0)
    print('    魔数   ', magic.decode(encoding='ascii', errors='replace'))
    print('    文件大小', size, '字节')
    print('    像素偏移', offset)
    w, h = struct.unpack_from('<ii', data, 18)
    bpp = struct.unpack_from('<H', data, 28)[0]
    print(f'    宽 {w}  高 {h}  位深 {bpp}')

    print('  常见格式的魔数（读文件前 8 字节就能判断类型）：')
    magics = [
        (b'\x89PNG\r\n\x1a\n', 'PNG'),
        (b'\xff\xd8\xff', 'JPEG'),
        (b'GIF89a', 'GIF'),
        (b'BM', 'BMP'),
        (b'PK\x03\x04', 'ZIP / docx / xlsx / jar'),
        (b'\x1f\x8b', 'gzip'),
        (b'%PDF', 'PDF'),
        (b'\x7fELF', 'ELF 可执行文件'),
        (b'MZ', 'Windows PE 可执行文件'),
        (b'SQLite format 3\x00', 'SQLite 数据库'),
    ]
    for magic, name in magics:
        print(f'    {binascii.hexlify(magic).decode():<20} {name}')

    # 写一个真实的文件并检测
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / 'test.bmp'
        f.write_bytes(data)
        head = f.read_bytes()[:8]
        detected = next((n for m, n in magics if head.startswith(m)), '未知')
        print('  实际写入文件并检测 →', detected)


# ------------------------------------------------------------ 自定义协议
def demo_protocol():
    """设计一个简单的二进制消息协议。"""
    # 帧格式：
    #   魔数 2B | 版本 1B | 类型 1B | 长度 2B | 序号 4B | 载荷 变长 | CRC 4B
    MAGIC = b'\xCA\xFE'
    VER = 1
    HEADER_FMT = '<2sBBHI'   # 2+1+1+2+4 = 10 字节

    def crc32(data: bytes) -> int:
        import zlib
        return zlib.crc32(data) & 0xFFFFFFFF

    def build(msg_type: int, seq: int, payload: bytes) -> bytes:
        header = struct.pack(HEADER_FMT, MAGIC, VER, msg_type,
                             len(payload), seq)
        body = header + payload
        return body + struct.pack('<I', crc32(body))

    def parse(frame: bytes):
        if len(frame) < 10 + 4:
            raise ValueError(f'帧太短：{len(frame)} 字节，至少需要 14')
        magic, ver, mtype, length, seq = struct.unpack_from(HEADER_FMT, frame, 0)
        if magic != MAGIC:
            raise ValueError(f'魔数不匹配：{magic!r}')
        if ver != VER:
            raise ValueError(f'版本不支持：{ver}')
        start = 10
        end = start + length
        if len(frame) < end + 4:
            raise ValueError(f'帧长度不足：声明载荷 {length} 字节 + CRC 4 字节，'
                             f'实际只有 {len(frame) - start} 字节')
        payload = frame[start:end]
        expected = struct.unpack_from('<I', frame, end)[0]
        actual = crc32(frame[:end])
        if expected != actual:
            raise ValueError(f'CRC 校验失败 计算值 {actual:#010x} '
                             f'与帧内 {expected:#010x} 不符')
        return {'ver': ver, 'type': mtype, 'seq': seq, 'payload': payload}

    print('  协议帧结构：魔数2B | 版本1B | 类型1B | 长度2B | 序号4B | 载荷 | CRC4B')
    frame = build(1, 1001, b'hello')
    print('  发出的帧 hex:', binascii.hexlify(frame).decode(),
          f'（{len(frame)} 字节）')
    print('  解析结果    ', parse(frame))

    frame2 = build(2, 1002, '你好'.encode('utf-8'))
    print('  中文载荷帧  ', binascii.hexlify(frame2).decode())
    r = parse(frame2)
    print('  解析并解码  ', r['payload'].decode('utf-8'))

    print('  异常处理演示：')
    # 魔数被改：直接改前两字节
    bad_magic = bytes(bytearray(frame))
    bad_magic = frame.replace(frame[:2], b'\x00\x00', 1)
    # CRC 被改：改最后一字节
    bad_crc = frame[:-1] + bytes([frame[-1] ^ 0xFF])
    cases = [
        ('魔数被改', bad_magic),
        ('CRC 被改', bad_crc),
        ('帧被截断', frame[:5]),
        ('载荷变短', frame[:-1]),
    ]
    for desc, bad in cases:
        try:
            parse(bad)
            print(f'    {desc:<10} 竟然通过了？')
        except ValueError as e:
            print(f'    {desc:<10} → {type(e).__name__}: {e}')


# --------------------------------------------------- int.from_bytes 对照
def demo_from_bytes():
    """不是所有场景都需要 struct。"""
    raw = b'\x01\x00\x00\x00'
    print('  raw =', binascii.hexlify(raw).decode())
    print('  struct.unpack("<I")  ', struct.unpack('<I', raw)[0])
    print('  int.from_bytes(小端) ', int.from_bytes(raw, 'little'))
    print('  int.from_bytes(大端) ', int.from_bytes(raw, 'big'))
    print('  int.to_bytes(5, 4, "little")',
          binascii.hexlify((5).to_bytes(4, 'little')).decode())

    print('  何时用哪个：')
    print('    struct   —— 混合类型、有字符串、有浮点、需要一次解析多个字段')
    print('    int.from_bytes —— 只有一个大整数（如哈希、ID、位图）')
    print('    bytes.hex() —— 只想看十六进制，不需要转数字')

    # 位操作场景
    flags = b'\x2a'
    v = flags[0]
    print('  位标志 0x2A =', binascii.hexlify(flags).decode())
    for i in range(8):
        print(f'    bit {i} = {(v >> i) & 1}', end='')
    print()
    print('  → 单个字节读位直接用索引 + 移位，比 struct 更直观')


def demo_performance():
    """struct 在处理大量二进制数据时远快于手工解析。"""
    import time
    n = 100000
    data = b''.join(struct.pack('<IHH', i, i % 65536, i % 32768)
                    for i in range(n))
    print(f'  构造 {n} 条记录共 {len(data)} 字节（每记录 8 字节）')

    t0 = time.perf_counter()
    out = []
    for i in range(n):
        out.append(struct.unpack_from('<IHH', data, i * 8))
    t1 = time.perf_counter()

    # 手工用切片 + int.from_bytes
    t2 = time.perf_counter()
    out2 = []
    for i in range(n):
        off = i * 8
        out2.append((int.from_bytes(data[off:off + 4], 'little'),
                     int.from_bytes(data[off + 4:off + 6], 'little'),
                     int.from_bytes(data[off + 6:off + 8], 'little')))
    t3 = time.perf_counter()

    print(f'    struct.unpack_from  {(t1 - t0) * 1000:>8.1f} ms')
    print(f'    手工切片+from_bytes {(t3 - t2) * 1000:>8.1f} ms')
    print(f'    结果一致            {out == out2}')
    ratio = (t3 - t2) / max(t1 - t0, 1e-9)
    print(f'  → struct 快约 {ratio:.1f} 倍，且代码短得多')

    # memoryview 省掉字节切片复制，理论上更快
    t6 = time.perf_counter()
    mv = memoryview(data)
    out3 = [struct.unpack_from('<IHH', mv, i * 8) for i in range(n)]
    t7 = time.perf_counter()
    print(f'    memoryview 版本      {(t7 - t6) * 1000:>8.1f} ms')
    print(f'    与首版结果一致        {out3 == out}')
    if (t7 - t6) < (t1 - t0):
        print('    → memoryview 确实更快（省掉了切片的内存复制）')
    else:
        print('    → 本次 memoryview 没有更快：小切片复制本来就很便宜，')
        print('      而 memoryview 的创建本身有开销，数据量大时才体现出优势')


def main():
    print('=== 1. 格式符与基础打包 ===')
    demo_basic()
    print('=== 2. 字节序 ===')
    demo_endian()
    print('=== 3. 对齐与 calcsize ===')
    demo_size_vs_calcsize()
    print('=== 4. 定长与变长字符串 ===')
    demo_string()
    print('=== 5. 解析真实文件头 ===')
    demo_file_header()
    print('=== 6. 自定义二进制协议 ===')
    demo_protocol()
    print('=== 7. int.from_bytes 对照 ===')
    demo_from_bytes()
    print('=== 8. 性能对比 ===')
    demo_performance()


if __name__ == '__main__':
    main()
