# 实例125：类方法与静态方法
#
# 题目：分清实例方法、类方法（classmethod）、静态方法（staticmethod）三者的区别与适用场景。
#
# 程序分析：实例方法第一个参数是 self（实例）；
#           类方法第一个参数是 cls（类本身），可通过类名直接调用；
#           静态方法没有约定参数，就是个「挂在类命名空间下的普通函数」。

class Temperature:
    unit = 'C'

    def __init__(self, celsius):
        self.celsius = celsius

    # 实例方法：需要访问实例数据
    def to_fahrenheit(self):
        return self.celsius * 9 / 5 + 32

    # 类方法：最经典的用途是「替代构造函数」
    @classmethod
    def from_fahrenheit(cls, f):
        """用华氏温度创建实例。"""
        return cls((f - 32) * 5 / 9)

    @classmethod
    def from_kelvin(cls, k):
        return cls(k - 273.15)

    # 类方法也能读写类变量，且会被子类继承时自动指向子类
    @classmethod
    def describe_unit(cls):
        return f'当前单位: {cls.unit}'

    # 静态方法：与类相关但不需要 self / cls
    @staticmethod
    def is_valid(celsius):
        return -273.15 <= celsius <= 1000


t1 = Temperature(25)
t2 = Temperature.from_fahrenheit(212)
t3 = Temperature.from_kelvin(300)
print(f'{t1.celsius}°C, {t2.celsius:.2f}°C, {t3.celsius:.2f}°C')
print(Temperature.describe_unit())
print('100 是否合法:', Temperature.is_valid(100))
print('-500 是否合法:', Temperature.is_valid(-500))


# 1) 类方法的继承特性：cls 会指向实际调用的子类
class Fahrenheit(Temperature):
    unit = 'F'

    def to_fahrenheit(self):
        return self.celsius


son = Fahrenheit.from_kelvin(300)
print('子类调用类方法返回的类型:', type(son).__name__)
print('子类调用 describe_unit:', Fahrenheit.describe_unit(), '(自动指向子类)')
print('父类调用 describe_unit:', Temperature.describe_unit())


# 2) 单例模式：类方法实现
class Singleton:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance


a, b = Singleton(), Singleton()
print('两次创建是同一对象:', a is b)


# 3) 三种方法的调用方式对比
class Demo:
    def instance_method(self):
        return 'instance'

    @classmethod
    def class_method(cls):
        return f'class -> {cls.__name__}'

    @staticmethod
    def static_method():
        return 'static'


d = Demo()
print('实例调用实例方法:', d.instance_method())
print('类调用类方法:', Demo.class_method())
print('实例调用类方法:', d.class_method())
print('类调用静态方法:', Demo.static_method())
print('实例调用静态方法:', d.static_method())

# 4) 静态方法本质就是普通函数，可以单独取出来用
f = Demo.static_method
print('取出后直接调用:', f())

# 5) 什么时候用哪个
#   - 需要访问 self 的数据          -> 实例方法
#   - 需要造对象 / 访问类变量        -> 类方法（工厂模式首选）
#   - 逻辑相关但不需要类或实例状态   -> 静态方法
