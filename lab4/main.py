import random
from abc import ABC, abstractmethod


# =====================================================================
# 公用：一个最简单的单位
# =====================================================================

class Unit:
    """单位，三个模式都会用到，所以放在最前面。"""

    def __init__(self, name: str, hp: int) -> None:
        self.name = name
        self.hp = hp

    def __str__(self) -> str:
        return f"{self.name}(hp={self.hp})"


# =====================================================================
# 1. Strategy (Стратегия)
# =====================================================================


class DamageStrategy(ABC):
    """策略接口：把「怎么算伤害」这件事单独拿出来。

    如果不用策略，attack() 里就会长成这样：
        if mode == "normal": ...
        elif mode == "critical": ...
    每加一种算法就要改一次 attack()。
    """

    @abstractmethod
    def calculate(self, base_damage: int) -> int:
        ...


class NormalDamage(DamageStrategy):
    def calculate(self, base_damage: int) -> int:
        return base_damage


class CriticalDamage(DamageStrategy):
    def calculate(self, base_damage: int) -> int:
        return base_damage * 2


class PiercingDamage(DamageStrategy):
    """穿甲：无视护甲，所以固定额外加伤。"""

    def calculate(self, base_damage: int) -> int:
        return base_damage + 10


class Fighter(Unit):
    """会打架的单位。它自己不知道伤害怎么算，交给策略对象。"""

    def __init__(self, name: str, hp: int) -> None:
        super().__init__(name, hp)
        # 默认策略：普通伤害
        self._strategy: DamageStrategy = NormalDamage()

    def set_strategy(self, strategy: DamageStrategy) -> None:
        """运行时换算法，不用改类，也不用重建对象。"""
        self._strategy = strategy

    def attack(self, base_damage: int) -> int:
        return self._strategy.calculate(base_damage)


# =====================================================================
# 2. Chain of Responsibility (Цепочка обязанностей)
# =====================================================================


class DamageHandler(ABC):
    """责任链上的一个环节。

    每个环节做两件事：
      1. 处理一部分（或全部）问题；
      2. 如果还没处理完，就交给下一个环节。
    """

    def __init__(self) -> None:
        self._next: "DamageHandler | None" = None

    def set_next(self, handler: "DamageHandler") -> "DamageHandler":
        self._next = handler
        return handler

    def handle(self, damage: int, target: Unit) -> int:
        remaining = self.process(damage, target)
        if remaining <= 0:
            return 0
        if self._next is not None:
            return self._next.handle(remaining, target)
        return remaining

    @abstractmethod
    def process(self, damage: int, target: Unit) -> int:
        """返回剩下的伤害。返回 0 表示这个环节把它吃掉了。"""


class DodgeHandler(DamageHandler):
    """闪避：有一定概率完全躲开。"""

    def __init__(self, chance: float) -> None:
        super().__init__()
        self.chance = chance

    def process(self, damage: int, target: Unit) -> int:
        if random.random() < self.chance:
            print(f"    dodge: {target.name} avoided the hit")
            return 0
        return damage


class ArmorHandler(DamageHandler):
    """护甲：固定减伤，但减不到负数。"""

    def __init__(self, armor: int) -> None:
        super().__init__()
        self.armor = armor

    def process(self, damage: int, target: Unit) -> int:
        reduced = max(0, damage - self.armor)
        print(f"    armor {self.armor}: {damage} -> {reduced}")
        return reduced


class HpHandler(DamageHandler):
    """最后一步：真正扣血。"""

    def process(self, damage: int, target: Unit) -> int:
        target.hp = max(0, target.hp - damage)
        print(f"    hp: {target.name} took {damage}, now {target.hp}")
        return damage


def build_damage_chain() -> DamageHandler:
    """把三个环节串起来，并返回链头。"""
    dodge = DodgeHandler(chance=0.3)
    armor = ArmorHandler(armor=5)
    hp = HpHandler()

    dodge.set_next(armor).set_next(hp)
    return dodge


# =====================================================================
# 3. Iterator (Итератор)
# =====================================================================


class ArmyIterator:
    """自己实现的迭代器：记住「现在走到第几个了」。

    外部拿到的只有一个 next()，看不到 Army 内部是用 list 还是别的结构。
    """

    def __init__(self, units: list[Unit]) -> None:
        self._units = units
        self._position = 0

    def __iter__(self) -> "ArmyIterator":
        return self

    def __next__(self) -> Unit:
        if self._position >= len(self._units):
            raise StopIteration
        unit = self._units[self._position]
        self._position += 1
        return unit


class Army:
    """军队：内部怎么存是它自己的事，对外只提供「能遍历」。"""

    def __init__(self) -> None:
        self._units: list[Unit] = []

    def add(self, unit: Unit) -> None:
        self._units.append(unit)

    def __iter__(self) -> ArmyIterator:
        return ArmyIterator(self._units)


# =====================================================================
# demo
# =====================================================================


def main() -> None:
    # 固定随机种子，保证每次运行输出一样，方便截图
    random.seed(7)

    print("=== 1. Strategy ===")
    fighter = Fighter("Attacker", hp=100)
    print(f"  base damage = 15")
    for strategy in (NormalDamage(), CriticalDamage(), PiercingDamage()):
        fighter.set_strategy(strategy)
        print(f"  {type(strategy).__name__:<16} -> {fighter.attack(15)}")

    print("\n=== 2. Chain of Responsibility ===")
    defender = Fighter("Defender", hp=100)
    chain = build_damage_chain()
    for i in range(3):
        print(f"  attack #{i + 1} (30 damage):")
        chain.handle(30, defender)
    print(f"  result: {defender}")

    print("\n=== 3. Iterator ===")
    army = Army()
    army.add(Fighter("Archer", hp=80))
    army.add(Fighter("Knight", hp=150))
    army.add(Fighter("Mage", hp=60))

    print("  units in army:")
    for unit in army:
        print(f"    {unit}")

    # 再看一遍：每次 for 都会拿到一个新迭代器，从头开始
    print("  second pass:")
    for unit in army:
        print(f"    {unit.name}")


if __name__ == "__main__":
    main()
