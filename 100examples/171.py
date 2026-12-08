# 题目：IP 地址处理（ipaddress 模块）
# 以前判断 IP 合法性得手写正则（容易漏边界），Python 3.3 起有 ipaddress 模块：
#   - IPv4Address / IPv6Address     单个地址
#   - IPv4Network / IPv6Network     网段
#   - IPv4Interface                 带掩码的接口地址
# 还能做进制转换、网段包含判断、子网切分，做运维脚本非常顺手。

import ipaddress as ip


def validate(text):
    """判断是地址还是网段，返回 (类型, 对象, 版本)。"""
    try:
        obj = ip.ip_address(text)
        return '地址', obj, obj.version
    except ValueError:
        pass
    try:
        obj = ip.ip_network(text, strict=False)   # strict=False 允许 192.168.1.5/24
        return '网段', obj, obj.version
    except ValueError:
        return None, None, None


def describe(addr):
    """把一个 IPv4 地址的各个部分摊开。"""
    a = ip.ip_address(addr)
    return {
        '地址': str(a),
        '整数': int(a),
        '十六进制': hex(int(a)),
        '二进制': bin(int(a))[2:].zfill(32) if a.version == 4 else bin(int(a))[2:],
        '是否私有': a.is_private,
        '是否回环': a.is_loopback,
        '是否保留': a.is_reserved,
        '是否全局': a.is_global,
    }


def network_info(cidr):
    try:
        net = ip.ip_network(cidr, strict=False)
    except ValueError as e:
        return {'错误': str(e)}
    info = {
        '网段': str(net),
        '版本': net.version,
        '网络地址': str(net.network_address),
        '广播地址': str(net.broadcast_address),
        '掩码': str(net.netmask),
        '反掩码': str(net.hostmask),
        '前缀长度': net.prefixlen,
        '总地址数': net.num_addresses,
        '可用主机数': max(0, net.num_addresses - 2),
    }
    if net.prefixlen >= 31:
        info['可用主机数'] = net.num_addresses if net.prefixlen < 31 else net.num_addresses
    return info


def subnet_split(cidr, new_prefix):
    """切分子网。"""
    net = ip.ip_network(cidr, strict=False)
    try:
        return list(net.subnets(new_prefix=new_prefix))
    except ValueError as e:
        return [f'无法切分: {e}']


def calc_network(ip_addr, mask):
    """手算网络地址：IP & 掩码。这里用整数与运算展示原理。"""
    a = ip.ip_address(ip_addr)
    m = ip.ip_address(mask)
    network_int = int(a) & int(m)
    return ip.ip_address(network_int), bin(int(a))[2:].zfill(32), bin(int(m))[2:].zfill(32)


def check_in(ip_addr, cidr):
    return ip.ip_address(ip_addr) in ip.ip_network(cidr, strict=False)


if __name__ == '__main__':
    print('=== 合法性判断 ===')
    for text in ['192.168.1.1', '256.1.1.1', '192.168.1.0/24',
                 '10.0.0.5/8', '::1', '2001:db8::1', 'abc', '1.2.3']:
        kind, obj, ver = validate(text)
        if kind:
            print(f'  {text:16} -> {kind} IPv{ver}: {obj}')
        else:
            print(f'  {text:16} -> 非法')
    print()

    print('=== 单地址拆解 ===')
    for k, v in describe('192.168.100.200').items():
        print(f'  {k:8}: {v}')
    print()

    print('=== 网段信息 ===')
    for cidr in ['192.168.1.0/24', '10.0.0.0/8', '172.16.5.0/26']:
        info = network_info(cidr)
        print(f'  {cidr}')
        for k, v in info.items():
            print(f'    {k:8}: {v}')
        print()

    print('=== 特殊网段 ===')
    for cidr, note in [('10.0.0.0/8', '私有 A 类'),
                       ('172.16.0.0/12', '私有 B 类'),
                       ('192.168.0.0/16', '私有 C 类'),
                       ('127.0.0.0/8', '回环'),
                       ('169.254.0.0/16', '链路本地（APIPA）'),
                       ('0.0.0.0/0', '默认路由')]:
        net = ip.ip_network(cidr)
        print(f'  {cidr:16} {note:22} 私有={net.is_private} 全局={net.is_global}')
    print()

    print('=== 地址归属判断 ===')
    tests = [
        ('192.168.1.50', '192.168.1.0/24'),
        ('192.168.2.50', '192.168.1.0/24'),
        ('10.1.2.3', '10.0.0.0/8'),
        ('8.8.8.8', '10.0.0.0/8'),
    ]
    for addr, cidr in tests:
        print(f'  {addr:14} in {cidr:16} ? {check_in(addr, cidr)}')
    print()

    print('=== 子网切分 192.168.1.0/24 -> /26 ===')
    for sub in subnet_split('192.168.1.0/24', 26):
        print(f'  {sub}  主机 {sub.network_address + 1} ~ {sub.broadcast_address - 1}')
    print()

    print('=== 手算网络地址（IP & 掩码）===')
    net_addr, ip_bin, mask_bin = calc_network('192.168.100.200', '255.255.255.192')
    print(f'  IP  : {ip_bin}')
    print(f'  掩码: {mask_bin}')
    print(f'  网络: {bin(int(net_addr))[2:].zfill(32)} -> {net_addr}')
    print('  验证:', ip.ip_interface('192.168.100.200/26').network)
    print()

    print('=== 地址与整数互转（做排序、存库很实用）===')
    for addr in ['0.0.0.1', '192.168.1.1', '255.255.255.255']:
        a = ip.ip_address(addr)
        back = ip.ip_address(int(a))
        print(f'  {addr:16} -> {int(a):>10} -> {back}')
    print()

    print('=== 地址排序 ===')
    addrs = ['10.0.0.100', '10.0.0.9', '9.255.255.255', '10.0.1.1']
    print('  字符串排序:', sorted(addrs), '<- 10.0.0.100 排在了 10.0.0.9 前面，错')
    print('  按地址排序:', [str(a) for a in sorted(ip.ip_address(x) for x in addrs)])
    print()

    print('=== 异常处理 ===')
    for bad in ['192.168.1.0/33', '999.1.1.1', '192.168.1.1/abc']:
        try:
            ip.ip_network(bad)
        except ValueError as e:
            print(f'  {bad:18} -> {e}')
