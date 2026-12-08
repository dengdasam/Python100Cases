# 题目：通用数据校验器
# 手写 if-else 校验很快会失控：规则散落、错误信息不统一、无法复用。
# 用「装饰器注册 + 规则收集」的方式可以做到声明式校验：
#   @rule(字段名, 校验函数, 错误消息)
# 校验结果一次性返回所有错误，而不是遇到第一个就抛异常——
# 表单场景必须这样，否则用户体验极差。

from collections import namedtuple
from datetime import datetime

Error = namedtuple('Error', 'field message value')


class ValidationError(Exception):
    def __init__(self, errors):
        self.errors = errors
        super().__init__(f'{len(errors)} 个字段校验失败')


class Validator:
    """规则注册在类上，实例校验数据。"""

    def __init__(self):
        self._rules = []

    def rule(self, field, check, message, when=None):
        """when 用于条件校验：只在条件满足时执行。"""
        self._rules.append((field, check, message, when))
        return self

    def validate(self, data, strict=False):
        errors = []
        for field, check, message, when in self._rules:
            if when and not when(data):
                continue
            value = data.get(field)
            try:
                ok = check(value, data)
            except Exception as e:                    # 规则本身抛错也要兜住
                ok = False
                message = f'{message}（校验异常: {e}）'
            if not ok:
                errors.append(Error(field, message, value))

        if strict:
            declared = {r[0] for r in self._rules}
            for k in data:
                if k not in declared:
                    errors.append(Error(k, '未知字段', data[k]))

        if errors:
            raise ValidationError(errors)
        return True


# ---------- 常用校验函数 ----------

def required(v, _):
    return v is not None and str(v).strip() != ''


def length_between(lo, hi):
    def check(v, _):
        return v is None or lo <= len(str(v)) <= hi
    return check


def is_int(v, _):
    return v is None or (isinstance(v, int) and not isinstance(v, bool))


def range_of(lo, hi):
    def check(v, _):
        if v is None:
            return True
        try:
            return lo <= float(v) <= hi
        except (TypeError, ValueError):
            return False
    return check


def matches(pattern):
    import re
    compiled = re.compile(pattern)

    def check(v, _):
        return v is None or bool(compiled.fullmatch(str(v)))
    return check


def one_of(options):
    def check(v, _):
        return v is None or v in options
    return check


def is_date(fmt='%Y-%m-%d'):
    def check(v, _):
        if v is None:
            return True
        try:
            datetime.strptime(str(v), fmt)
            return True
        except ValueError:
            return False
    return check


def equals_field(other):
    """跨字段校验：确认两次输入一致。"""
    def check(v, data):
        return v == data.get(other)
    return check


def required_if(field, value):
    """当 field == value 时本字段必填。"""
    return lambda d: d.get(field) == value


# ---------- 具体业务校验器 ----------

class UserForm(Validator):
    def __init__(self):
        super().__init__()
        self.rule('name', required, '姓名必填')
        self.rule('name', length_between(2, 20), '姓名长度需在 2~20 之间')
        self.rule('age', is_int, '年龄必须是整数')
        self.rule('age', range_of(18, 120), '年龄需在 18~120 之间')
        self.rule('email', required, '邮箱必填')
        self.rule('email', matches(r'[\w.+-]+@[\w-]+\.[\w.]+'), '邮箱格式不正确')
        self.rule('role', one_of({'admin', 'editor', 'viewer'}), '角色必须是 admin/editor/viewer')
        self.rule('birthday', is_date(), '生日格式需为 YYYY-MM-DD')
        self.rule('phone', required, '手机号必填', when=required_if('role', 'admin'))
        self.rule('phone', matches(r'1[3-9]\d{9}'), '手机号格式不正确')
        self.rule('confirm_email', equals_field('email'), '两次邮箱不一致')


class OrderForm(Validator):
    def __init__(self):
        super().__init__()
        self.rule('sku', required, 'SKU 必填')
        self.rule('sku', matches(r'SKU-\d{5}'), 'SKU 格式需为 SKU-数字5位')
        self.rule('qty', is_int, '数量必须是整数')
        self.rule('qty', range_of(1, 999), '数量需在 1~999 之间')
        self.rule('price', range_of(0.01, 99999), '单价需在 0.01~99999 之间')
        self.rule('address', required, '收货地址必填')
        self.rule('address', length_between(5, 100), '地址长度需在 5~100 之间')
        self.rule('remark', length_between(0, 200), '备注不能超过 200 字')


def report(validator, data, title):
    print(f'  --- {title} ---')
    try:
        validator.validate(data)
        print('    [通过]')
        return True
    except ValidationError as e:
        print(f'    [失败] {len(e.errors)} 处问题:')
        for err in e.errors:
            shown = repr(err.value) if err.value is not None else '(空)'
            print(f'      {err.field:14} {err.message:28} 当前值={shown}')
        return False


if __name__ == '__main__':
    uf = UserForm()

    print('=== 用户表单校验 ===')
    report(uf, {
        'name': '张三', 'age': 28, 'email': 'zhang@example.com',
        'role': 'editor', 'birthday': '1998-05-20',
        'confirm_email': 'zhang@example.com',
    }, '正常数据')

    report(uf, {
        'name': '', 'age': '二十八', 'email': 'zhang@',
        'role': 'guest', 'birthday': '1998/05/20',
        'confirm_email': 'other@example.com',
    }, '多个错误同时出现')

    report(uf, {
        'name': '李四', 'age': 30, 'email': 'li@example.com',
        'role': 'admin', 'birthday': '1995-01-01',
        'confirm_email': 'li@example.com',
    }, 'admin 缺手机号（条件校验触发）')

    report(uf, {
        'name': '王五', 'age': True, 'email': 'w@example.com',
        'role': 'viewer', 'confirm_email': 'w@example.com',
    }, '布尔值冒充整数（isinstance 陷阱）')
    print()

    print('=== 订单表单校验 ===')
    of = OrderForm()
    report(of, {
        'sku': 'SKU-10023', 'qty': 3, 'price': 299.0,
        'address': '浙江省宁波市鄞州区某某路 1 号', 'remark': '尽快发货',
    }, '正常订单')

    report(of, {
        'sku': 'SKU-123', 'qty': 0, 'price': 0,
        'address': '短', 'remark': 'x' * 201,
    }, '多处越界')
    print()

    print('=== 严格模式：拒绝未声明的字段 ===')
    try:
        uf.validate({'name': '张三', 'age': 28, 'email': 'z@e.com',
                     'role': 'viewer', 'confirm_email': 'z@e.com',
                     'hack': '乱传的字段'}, strict=True)
    except ValidationError as e:
        for err in e.errors:
            print(f'    {err.field}: {err.message}')
    print()

    print('=== 为什么不用抛异常的链式校验 ===')
    print('  抛异常版本遇到第一个错误就中断，用户要改 5 次才能提交成功；')
    print('  收集式校验一次返回全部错误，用户体验完全不同。')
    print()

    print('=== is_int 的陷阱说明 ===')
    print('  isinstance(True, int) 是 True，因为 bool 是 int 的子类')
    print('  实际结果:', isinstance(True, int), ' 加上 not isinstance(v, bool) 才能排除')
