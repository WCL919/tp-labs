import random
from abc import ABC, abstractmethod

# 最简单的单位，三个模式都要用

class Unit:
    def __init__(self, name, hp):
        self.name = name
        self.hp = hp

    def __str__(self):
        return f"{self.name}(hp={self.hp})"


#1. Strategy

class DamageStrategy(ABC):
    @abstractmethod
    def calculate(self, base_damage):
        pass

class NormalDamage(DamageStrategy):
    def calculate(self, base_damage):
        return base_damage

class CriticalDamage(DamageStrategy):
    def calculate(self, base_damage):
        return base_damage * 2

class PiercingDamage(DamageStrategy):
    def calculate(self, base_damage):
        # 穿甲，先随便加 10，以后再调
        return base_damage + 10

class Fighter(Unit):
    def __init__(self, name, hp):
        super().__init__(name, hp)
        self._strategy = NormalDamage()   # 默认普通伤害

    def set_strategy(self, strategy):
        self._strategy = strategy

    def attack(self, base_damage):
        return self._strategy.calculate(base_damage)


#2. Chain of Responsibility 

class DamageHandler(ABC):
    def __init__(self):
        self._next = None

    def set_next(self, handler):
        self._next = handler
        return handler   # 返回 handler 才能连着写 a.set_next(b).set_next(c)

    def handle(self, damage, target):
        remaining = self.process(damage, target)
        # 伤害被吃光了就不用往后传了
        if remaining <= 0:
            return 0
        if self._next is not None:
            return self._next.handle(remaining, target)
        return remaining

    @abstractmethod
    def process(self, damage, target):
        pass

class DodgeHandler(DamageHandler):
    def __init__(self, chance):
        super().__init__()
        self.chance = chance

    def process(self, damage, target):
        if random.random() < self.chance:
            print(f"    dodge: {target.name} avoided the hit")
            return 0
        return damage

class ArmorHandler(DamageHandler):
    def __init__(self, armor):
        super().__init__()
        self.armor = armor

    def process(self, damage, target):
        reduced = max(0, damage - self.armor)   # 不能减成负数
        print(f"    armor {self.armor}: {damage} -> {reduced}")
        return reduced

class HpHandler(DamageHandler):
    def process(self, damage, target):
        target.hp = max(0, target.hp - damage)
        print(f"    hp: {target.name} took {damage}, now {target.hp}")
        return damage

def build_damage_chain():
    dodge = DodgeHandler(chance=0.3)
    armor = ArmorHandler(armor=5)
    hp = HpHandler()

    dodge.set_next(armor).set_next(hp)
    return dodge   # 返回链头就行

# TODO: 

class ArmyIterator:
    def __init__(self, units):
        self._units = units
        self._position = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self._position >= len(self._units):
            raise StopIteration
        unit = self._units[self._position]
        self._position += 1
        return unit

class Army:
    def __init__(self):
        self._units = []

    def add(self, unit):
        self._units.append(unit)

    def __iter__(self):
        # 每次 for 都新建一个迭代器，所以能遍历很多次
        return ArmyIterator(self._units)


# demo ----------

def main():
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

    print("  second pass:")
    for unit in army:
        print(f"    {unit.name}")

if __name__ == "__main__":
    main()