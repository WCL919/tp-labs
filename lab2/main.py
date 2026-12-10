from abc import ABC, abstractmethod

# ABC = Abstract Base Class，Python 里用来做抽象类和接口的基类。
# 继承它以后，带 @abstractmethod 标记的方法子类必须实现，否则报错。

class GameObject(ABC):
    def __init__(self, object_id, name, x = 0, y = 0):
        # 前面加下划线 _ 是 Python 的习惯，表示「这是内部字段，别直接改，
        # 要通过 getId() / getName() 这些方法来读」。
        self._id = object_id
        self._name = name
        self._x = x
        self._y = y

    def getId(self):
        return self._id

    def getName(self):
        return self._name

    def getX(self):
        return self._x

    def getY(self):
        return self._y

    def __str__(self):
        # 打印对象时自动调用这个方法。比如 print(archer) 会输出
        # Archer#1 'Archer' (0, 0)
        return f"{type(self).__name__}#{self._id} '{self._name}' ({self._x}, {self._y})"

class Attacker(ABC):
    @abstractmethod
    def attack(self, unit):
        ...

class Moveable(ABC):
    @abstractmethod
    def moveTo(self, x, y):
        ...

class Unit(GameObject, ABC):
    def __init__(self, object_id, name, max_hp, x = 0, y = 0):
        # super().__init__(...) 是调用父类 GameObject 的初始化，
        # 先把 id / 名字 / 坐标存好，再处理血量。
        super().__init__(object_id, name, x, y)
        # float() 转成小数，因为伤害可能带小数，血量跟着用小数。
        self._hp = float(max_hp)

    def isAlive(self):
        # 血量大于 0 就算活着
        return self._hp > 0

    def getHp(self):
        return self._hp

    def receiveDamage(self, damage):
        if damage < 0:
            raise ValueError("damage must not be negative")
        # max(0.0, ...) 是防止血量变成负数，最低就是 0。
        self._hp = max(0.0, self._hp - damage)

class Building(GameObject, ABC):
    def __init__(
        self,
        object_id,
        name,
        x = 0,
        y = 0,
        built = True):
        super().__init__(object_id, name, x, y)
        self._built = built

    def isBuilt(self):
        return self._built

class Archer(Unit, Attacker, Moveable):
    def __init__(
        self,
        object_id,
        name,
        max_hp = 100.0,
        damage = 15.0,
        x = 0,
        y = 0):
        super().__init__(object_id, name, max_hp, x, y)
        self._damage = damage

    def attack(self, unit):
        # 攻击 = 让对方掉血。具体掉多少由自己的 _damage 决定。
        unit.receiveDamage(self._damage)

    def moveTo(self, x, y):
        # 改坐标就行，父类里 _x / _y 已经存在。
        self._x = x
        self._y = y

class Fort(Building, Attacker):
    def __init__(
        self,
        object_id,
        name,
        damage = 40.0,
        x = 0,
        y = 0,
        built = True):
        super().__init__(object_id, name, x, y, built)
        self._damage = damage

    def attack(self, unit):
        unit.receiveDamage(self._damage)

class MobileHome(Building, Moveable):
    def moveTo(self, x, y):
        self._x = x
        self._y = y

def show_state(label, unit):
    # :<10 表示左对齐占 10 个字符，:>5.1f 表示右对齐保留 1 位小数，
    # 目的只是让输出整齐，不影响逻辑。
    print(f"  {label:<10} hp={unit.getHp():>5.1f}  alive={unit.isAlive()}")

#demo
def main():
    # 造四个对象。参数里的 max_hp / damage / x / y 都是可选的。
    archer = Archer(1, "Archer", max_hp=80, damage=15, x=0, y=0)
    defender = Archer(2, "Defender", max_hp=80, damage=15, x=3, y=4)
    fort = Fort(3, "Fort", damage=40, x=10, y=10)
    home = MobileHome(4, "MobileHome", x=-5, y=2)

    print("=== All game objects ===")
    for obj in (archer, defender, fort, home):
        print(f"  {obj}")

    print("\n=== Movement ===")
    # 只有实现了 Moveable 的类才有 moveTo，所以这里只能对 archer 和 home 调用。
    archer.moveTo(2, 2)
    home.moveTo(4, 4)
    print(f"  archer     -> ({archer.getX()}, {archer.getY()})")
    print(f"  mobilehome -> ({home.getX()}, {home.getY()})")
    print(f"  fort stays -> ({fort.getX()}, {fort.getY()})")

    print("\n=== Combat ===")
    show_state("start", defender)
    archer.attack(defender)  # 弓箭手打，15 点
    show_state("after x15", defender)
    fort.attack(defender)  # 要塞开炮，40 点
    show_state("after x40", defender)
    fort.attack(defender)  # 再 40 点，血量被压到 0
    show_state("after x40", defender)

    print("\n=== States ===")
    print(f"  defender is alive: {defender.isAlive()}")
    print(f"  archer is alive:   {archer.isAlive()}")
    print(f"  fort is built:     {fort.isBuilt()}")
    print(f"  mobilehome is built: {home.isBuilt()}")

# 只有直接运行这个文件时才执行 main()；被别的文件 import 时不执行。
if __name__ == "__main__":
    main()
