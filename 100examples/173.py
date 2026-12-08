# 题目：Base64 编码与数据校验
# 三个高频误用要分清：
#   Base64 是「编码」不是「加密」——任何人 base64.b64decode 就能看回原文
#   哈希是「单向」的——不可逆，用于校验完整性而非隐藏内容
#   HMAC 是「带密钥的哈希」——才能防篡改，纯哈希防不住
#
# 还要注意 Base64 的三种变体：
#   标准     A-Za-z0-9+/   末尾用 =
#   URL 安全 A-Za-z0-9-_   用于 URL，不用 =
#   两者不可混用，混用会解码失败

import base64
import binascii
import hashlib
import hmac
import uuid


def b64_roundtrip(data):
    encoded = base64.b64encode(data)
    decoded = base64.b64decode(encoded)
    return encoded.decode('ascii'), decoded


def b64_variants(data):
    std = base64.b64encode(data).decode()
    urlsafe = base64.urlsafe_b64encode(data).decode()
    return {
        '标准': std,
        'URL安全': urlsafe,
        '无填充': std.rstrip('='),
    }


def decode_any(text):
    """容错解码：自动补 padding，兼容 -_ 与 +/。"""
    t = text.strip().replace('-', '+').replace('_', '/')
    pad = len(t) % 4
    if pad:
        t += '=' * (4 - pad)
    try:
        return base64.b64decode(t, validate=False)
    except (binascii.Error, ValueError) as e:
        return f'解码失败: {e}'


def file_checksum(data, algo='sha256'):
    return hashlib.new(algo, data).hexdigest()


def chunked_hash(path, algo='sha256'):
    """大文件必须分块读，否则内存吃满。"""
    h = hashlib.new(algo)
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 16), b''):
            h.update(block)
    return h.hexdigest()


def salted_hash(text, salt=None):
    """加盐防彩虹表。盐要随机且每个用户不同。"""
    salt = salt or b'fixed-demo-salt'
    return hashlib.pbkdf2_hmac('sha256', text.encode(), salt, 100_000).hex()


def sign(data, key):
    """HMAC 签名：验证消息没被改过。"""
    return hmac.new(key, data, hashlib.sha256).hexdigest()


def verify(data, key, signature):
    """必须用 compare_digest，不能用 ==，否则有计时攻击风险。"""
    expected = sign(data, key)
    return hmac.compare_digest(expected, signature)


def uuid_demo():
    return {
        'uuid4 (随机)': str(uuid.uuid4()),
        'uuid1 (含时间与MAC)': str(uuid.uuid1()),
        'uuid5 (名字空间+名字，可复现)': str(uuid.uuid5(uuid.NAMESPACE_DNS, 'example.com')),
    }


if __name__ == '__main__':
    print('=== Base64 基础往返 ===')
    for text in ['hello', '你好，世界', '{"a":1}', '']:
        data = text.encode('utf-8')
        enc, dec = b64_roundtrip(data)
        print(f'  {text!r:16} -> {enc!r:28} -> {dec.decode("utf-8")!r}')
    print()

    print('=== 长度膨胀 ===')
    for n in (1, 2, 3, 6, 9):
        enc = base64.b64encode(b'x' * n)
        print(f'  {n} 字节 -> {len(enc)} 字符（膨胀 {len(enc) / n:.2f}x）')
    print('  Base64 每 3 字节变 4 字符，固定膨胀 33%')
    print()

    print('=== 三种变体（注意 URL 安全版）===')
    # 选一段会产生 + 和 / 的字节
    data = bytes([251, 255, 190, 255, 254, 255])
    v = b64_variants(data)
    for k, val in v.items():
        print(f'  {k:8}: {val}')
    print(f'  原始字节: {data.hex()}')
    print()

    print('=== 解码容错（补 padding / 换字符集）===')
    tests = ['aGVsbG8', 'aGVsbG8=', '-_-_', 'not-base64!!']
    for t in tests:
        r = decode_any(t)
        shown = r if isinstance(r, str) else repr(r)
        print(f'  {t:14} -> {shown}')
    print()

    print('=== Base64 不是加密 ===')
    secret_looking = base64.b64encode('我的密码是 123'.encode()).decode()
    print('  看起来乱码:', secret_looking)
    print('  随手解出来:', base64.b64decode(secret_looking).decode())
    print('  结论：Base64 只能防「肉眼识别」，不能保密')
    print()

    print('=== 哈希算法对比 ===')
    data = b'The quick brown fox jumps over the lazy dog'
    for algo in ('md5', 'sha1', 'sha256', 'sha512', 'blake2b'):
        print(f'  {algo:8} {file_checksum(data, algo)}')
    print()

    print('=== 哈希的三个特征 ===')
    print('  1. 确定性: 同样的输入永远同样的输出')
    h1 = file_checksum(b'abc')
    h2 = file_checksum(b'abc')
    print(f'     checksum("abc") 两次相同: {h1 == h2}')
    print('  2. 雪崩效应: 改一个字符，结果完全不同')
    print(f'     abc -> {file_checksum(b"abc")[:16]}...')
    print(f'     abd -> {file_checksum(b"abd")[:16]}...')
    print('  3. 不可逆: 无法从哈希倒推原文（只能暴力枚举）')
    print()

    print('=== 加盐哈希（存储密码的正确姿势）===')
    for salt in (b'salt1', b'salt2'):
        print(f'  盐={salt!r:10} -> {salted_hash("123456", salt)[:32]}...')
    print('  同一密码不同盐，哈希完全不同 -> 彩虹表失效')
    print('  生产环境请用 bcrypt / argon2，不要用 pbkdf2 手搓')
    print()

    print('=== HMAC 防篡改 ===')
    key = b'secret-key-demo'
    msg = b'transfer=100&to=alice'
    sig = sign(msg, key)
    print(f'  消息: {msg.decode()}')
    print(f'  签名: {sig[:32]}...')
    print(f'  原样验证: {verify(msg, key, sig)}')
    print(f'  篡改后验证: {verify(b"transfer=999&to=alice", key, sig)}')
    print(f'  换密钥验证: {verify(msg, b"wrong-key", sig)}')
    print()

    print('=== UUID 生成 ===')
    for k, v in uuid_demo().items():
        print(f'  {k:28} {v}')
    print()

    print('=== HMAC vs 纯哈希 的区别 ===')
    print('  纯哈希: 攻击者改了消息，重新算个哈希给你，你验不出来')
    print('  HMAC  : 没有密钥就算不出正确签名，改了必然露馅')
    print()

    print('=== 常见场景选择 ===')
    for scene, choice in [
        ('存密码            ', 'bcrypt / argon2（慢且加盐）'),
        ('校验文件完整性    ', 'SHA256（快）'),
        ('缓存键            ', 'MD5 或 blake2b（快，不涉安全）'),
        ('接口签名          ', 'HMAC-SHA256'),
        ('URL 传二进制参数   ', 'Base64 URL 安全版'),
        ('生成唯一 ID       ', 'uuid4，或用业务 ID + 时间戳'),
    ]:
        print(f'  {scene}-> {choice}')
