# 实例124：属性 property
#
# 题目：用 property 把方法伪装成属性访问，实现「读取时计算、赋值时校验」。
#
# 程序分析：property 让调用方写 obj.area 而不是 obj.area()，
#           同时保留计算或校验的能力。@cached_property（3.8+）还能缓存第一次的结果。

from functools import cached_property

# 1) 基础：只读属性
class Circle:
    def __init__(self, radius):
        self._radius = radius

    @property
    def area(self):
        """半径改变后，面积会自动重算，不需要手动同步。"""
        return 3.14159 * self._radius ** 2


c = Circle(2)
print('半径 2 的面积:', round(c.area, 4))
c._radius = 4
print('半径 4 的面积:', round(c.area, 4))
print('（访问方式写成 c.area，不是 c.area()）')

# 2) getter + setter：赋值时校验
class Temperature:
    def __init__(self, celsius=0):
        self.celsius = celsius            # 这里会走 setter

    @property
    def celsius(self):
        return self._celsius

    @celsius.setter
    def celsius(self, value):
        if value < -273.15:
            raise ValueError('低于绝对零度')
        self._celsius = value

    @property
    def fahrenheit(self):
        return self._celsius * 9 / 5 + 32

    @fahrenheit.setter
    def fahrenheit(self, value):
        self.celsius = (value - 32) * 5 / 9


t = Temperature(25)
print(f'{t.celsius}°C = {t.fahrenheit}°F')
t.fahrenheit = 212
print(f'设置华氏 212 后: {t.celsius}°C')

try:
    t.celsius = -300
except ValueError as e:
    print('校验生效:', e)

# 3) deleter：控制删除行为
class Config:
    def __init__(self):
        self._data = {'debug': True}

    @property
    def debug(self):
        return self._data.get('debug', False)

    @debug.setter
    def debug(self, value):
        self._data['debug'] = bool(value)

    @debug.deleter
    def debug(self):
        print('  删除 debug 配置，恢复默认')
        self._data.pop('debug', None)


cfg = Config()
print('初始:', cfg.debug)
del cfg.debug
print('删除后（取默认值）:', cfg.debug)

# 4) cached_property：只计算一次
class Dataset:
    def __init__(self, numbers):
        self.numbers = numbers
        self.compute_count = 0

    @cached_property
    def total(self):
        self.compute_count += 1
        return sum(self.numbers)


ds = Dataset([1, 2, 3, 4, 5])
print('第一次:', ds.total, '计算次数:', ds.compute_count)
print('第二次:', ds.total, '计算次数:', ds.compute_count, '（命中缓存）')

# 注意：cached_property 要求类没有定义 __slots__，且缓存后修改数据不会自动失效
ds.numbers.append(100)
print('修改数据后仍是旧值:', ds.total)
