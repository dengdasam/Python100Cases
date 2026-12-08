# 实例120：异常处理进阶
#
# 题目：掌握 try/except/else/finally 四个分支各自的执行时机，以及自定义异常与异常链。
#
# 程序分析：else 在「没有异常」时执行，finally 无论如何都执行。
#           raise ... from ... 保留原始异常，便于排查；否则会丢失现场。

# 1) 四个分支的执行顺序
def divide(a, b):
    try:
        result = a / b
    except ZeroDivisionError:
        print('  分支: except（除零）')
        return None
    except TypeError as e:
        print(f'  分支: except（类型错误: {e}）')
        return None
    else:
        print('  分支: else（没有异常才执行）')
        return result
    finally:
        print('  分支: finally（无论成功失败都执行）')


print('4/2 =', divide(4, 2))
print('1/0 =', divide(1, 0))
print("1/'a' =", divide(1, 'a'))

# 2) 多个异常合并捕获
def parse(value):
    try:
        return int(value)
    except (TypeError, ValueError) as e:
        return f'解析失败: {type(e).__name__}'


print(parse('42'))
print(parse('abc'))
print(parse(None))

# 3) 自定义异常：给业务错误一个明确的类型
class AppError(Exception):
    """所有业务异常的基类。"""


class ValidationError(AppError):
    def __init__(self, field, message):
        self.field = field
        self.message = message
        super().__init__(f'{field}: {message}')


def validate_age(age):
    if not isinstance(age, int):
        raise ValidationError('age', '必须是整数')
    if age < 0 or age > 150:
        raise ValidationError('age', '范围应在 0~150')
    return age


for value in (30, -1, 'abc'):
    try:
        validate_age(value)
        print(f'{value!r} 校验通过')
    except ValidationError as e:
        print(f'{value!r} 校验失败 -> {e} (字段={e.field})')

# 4) 只捕获预期的异常，不要写裸 except
try:
    validate_age(-5)
except AppError:
    print('用基类 AppError 捕获所有业务异常')

# 5) 异常链 raise ... from ...：保留原始现场
class ConfigError(AppError):
    pass


def load_config(text):
    try:
        return int(text)
    except ValueError as e:
        raise ConfigError('配置项必须是数字') from e


try:
    load_config('abc')
except ConfigError as e:
    print('外层异常:', e)
    print('原因:', type(e.__cause__).__name__, e.__cause__)

# 6) 异常信息里附带结构化数据
class ApiError(AppError):
    def __init__(self, code, detail):
        self.code = code
        self.detail = detail
        super().__init__(f'[{code}] {detail}')


try:
    raise ApiError(404, '资源不存在')
except ApiError as e:
    print(e.code, e.detail, '| 字符串形式:', e)
