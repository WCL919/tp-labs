"""实验 3：创建型设计模式。

四个模式各有一个小例子，全部围绕同一个游戏主题，这样四个例子看起来
像同一个项目里的四块，而不是四段互不相干的代码。

    1. Singleton       — GameConfig：整个游戏只有一份配置
    2. Factory Method  — 兵营造兵，子类决定造什么兵
    3. Abstract Factory— 种族工厂，一次造一整套（单位 + 塔）
    4. Builder         — 工程师一步步把要塞拼出来

"""

from abc import ABC, abstractmethod


class GameConfig:
    """单例：全局唯一的一份游戏配置。

    普通类每 new 一次就是一个新对象，单例保证不管 new 多少次，
    拿到的都是同一个。
    """

    # 类属性，存在类上而不是对象上，所以是全局共享的。
    _instance = None

    def __new__(cls):
        # __new__ 是创建对象时第一个被调用的方法，比 __init__ 还早。
        # 第一次调用时 _instance 是 None，就真正创建一个并记住；
        # 之后再调用，直接返回上次那个。
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.difficulty = "normal"
            cls._instance.map_size = 64
        return cls._instance



class Unit:
    """单位基类，三个模式都会用到。"""

    def __init__(self, name: str, hp: int, damage: int) -> None:
        self.name = name
        self.hp = hp
        self.damage = damage

    def describe(self) -> str:
        return f"{self.name} (hp={self.hp}, dmg={self.damage})"


class Archer(Unit):
    def __init__(self) -> None:
        super().__init__("Archer", 80, 15)


class Knight(Unit):
    def __init__(self) -> None:
        super().__init__("Knight", 150, 25)


class Barracks(ABC):
    """兵营：负责造兵。

    关键点是「造什么」不写死在这里，而是留给子类决定。
    父类只知道「有个办法能造出兵」，不知道具体是哪一种。
    """

    @abstractmethod
    def create_unit(self) -> Unit:
        """生产一个单位。具体生产什么，由子类说了算。"""


class ArcherBarracks(Barracks):
    def create_unit(self) -> Unit:
        return Archer()


class KnightBarracks(Barracks):
    def create_unit(self) -> Unit:
        return Knight()



class Tower:
    """塔，属于建筑，和 Unit 是两回事。"""

    def __init__(self, name: str, hp: int) -> None:
        self.name = name
        self.hp = hp

    def describe(self) -> str:
        return f"{self.name} (hp={self.hp})"


class ElfArcher(Unit):
    def __init__(self) -> None:
        super().__init__("Elf Archer", 70, 18)


class OrcArcher(Unit):
    def __init__(self) -> None:
        super().__init__("Orc Archer", 90, 12)


class ElfTower(Tower):
    def __init__(self) -> None:
        super().__init__("Elven Tower", 200)


class OrcTower(Tower):
    def __init__(self) -> None:
        super().__init__("Orcish Tower", 260)


class ArmyFactory(ABC):
    """抽象工厂：一次生产一整套相关的对象。

    和 Factory Method 的区别：
    - Factory Method 只造「一个」东西；
    - Abstract Factory 造「一族」东西，而且这一族必须配套。
    """

    @abstractmethod
    def create_unit(self) -> Unit:
        ...

    @abstractmethod
    def create_tower(self) -> Tower:
        ...


class ElfFactory(ArmyFactory):
    """精灵族工厂：造出来的一定是精灵的兵和精灵的塔。"""

    def create_unit(self) -> Unit:
        return ElfArcher()

    def create_tower(self) -> Tower:
        return ElfTower()


class OrcFactory(ArmyFactory):
    """兽人族工厂：同理，全套都是兽人的。"""

    def create_unit(self) -> Unit:
        return OrcArcher()

    def create_tower(self) -> Tower:
        return OrcTower()


def build_army(factory: ArmyFactory) -> None:
    """这段代码不知道自己在处理哪个种族——它只认 ArmyFactory。

    以后加一个 UndeadFactory，这个函数一行都不用改。"""
    unit = factory.create_unit()
    tower = factory.create_tower()
    print(f"  {type(factory).__name__}: {unit.describe()} + {tower.describe()}")



class Fort:
    """要造的东西：一堆零件的组合。"""

    def __init__(self) -> None:
        self.parts: list[str] = []

    def add(self, part: str) -> None:
        self.parts.append(part)

    def __str__(self) -> str:
        return "Fort[" + ", ".join(self.parts) + "]"


class FortBuilder:
    """建造者：把「造要塞」拆成一步一步的动作。

    每个方法都 return self，所以可以链式调用：
        builder.walls().towers().build()
    """

    def __init__(self) -> None:
        self._fort = Fort()

    def reset(self) -> "FortBuilder":
        """重新开始造一个新的，避免上一个的零件混进来。"""
        self._fort = Fort()
        return self

    def walls(self) -> "FortBuilder":
        self._fort.add("walls")
        return self

    def towers(self) -> "FortBuilder":
        self._fort.add("towers")
        return self

    def cannons(self) -> "FortBuilder":
        self._fort.add("cannons")
        return self

    def build(self) -> Fort:
        return self._fort


class Engineer:
    """指挥者（Director）：知道「标准配方」，但不关心具体怎么搭。

    它把建造顺序写死，Builder 只负责每个零件怎么装。
    """

    def __init__(self, builder: FortBuilder) -> None:
        self._builder = builder

    def build_small_fort(self) -> Fort:
        """小要塞：只要墙和塔。"""
        return self._builder.reset().walls().towers().build()

    def build_big_fort(self) -> Fort:
        """大要塞：墙、塔、炮。"""
        return self._builder.reset().walls().towers().cannons().build()



#demo =====================================================================


def main() -> None:
    print("=== 1. Singleton ===")
    config_a = GameConfig()
    config_b = GameConfig()
    print(f"  config_a is config_b: {config_a is config_b}")
    config_a.difficulty = "hard"
    print(f"  after change, config_b.difficulty = {config_b.difficulty}")

    print("\n=== 2. Factory Method ===")
    for barracks in (ArcherBarracks(), KnightBarracks()):
        unit = barracks.create_unit()
        print(f"  {type(barracks).__name__} -> {unit.describe()}")

    print("\n=== 3. Abstract Factory ===")
    for factory in (ElfFactory(), OrcFactory()):
        build_army(factory)

    print("\n=== 4. Builder ===")
    engineer = Engineer(FortBuilder())
    print(f"  small: {engineer.build_small_fort()}")
    print(f"  big:   {engineer.build_big_fort()}")


if __name__ == "__main__":
    main()
