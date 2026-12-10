from abc import ABC, abstractmethod

class GameConfig:# 类属性，存在类上而不是对象上，所以是全局共享的。
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.difficulty = "normal"
            cls._instance.map_size = 64
        return cls._instance

class Unit:
    def __init__(self, name, hp, damage):
        self.name = name
        self.hp = hp
        self.damage = damage

    def describe(self):
        return f"{self.name} (hp={self.hp}, dmg={self.damage})"

class Archer(Unit):
    def __init__(self):
        super().__init__("Archer", 80, 15)

class Knight(Unit):
    def __init__(self):
        super().__init__("Knight", 150, 25)

class Barracks(ABC):
    @abstractmethod
    def create_unit(self):
        ...

class ArcherBarracks(Barracks):
    def create_unit(self):
        return Archer()

class KnightBarracks(Barracks):
    def create_unit(self):
        return Knight()

class Tower:
    def __init__(self, name, hp):
        self.name = name
        self.hp = hp

    def describe(self):
        return f"{self.name} (hp={self.hp})"

class ElfArcher(Unit):
    def __init__(self):
        super().__init__("Elf Archer", 70, 18)

class OrcArcher(Unit):
    def __init__(self):
        super().__init__("Orc Archer", 90, 12)

class ElfTower(Tower):
    def __init__(self):
        super().__init__("Elven Tower", 200)

class OrcTower(Tower):
    def __init__(self):
        super().__init__("Orcish Tower", 260)

class ArmyFactory(ABC):
    @abstractmethod
    def create_unit(self):
        ...

    @abstractmethod
    def create_tower(self):
        ...

class ElfFactory(ArmyFactory):
    def create_unit(self):
        return ElfArcher()

    def create_tower(self):
        return ElfTower()

class OrcFactory(ArmyFactory):
    def create_unit(self):
        return OrcArcher()

    def create_tower(self):
        return OrcTower()

def build_army(factory):
    unit = factory.create_unit()
    tower = factory.create_tower()
    print(f"  {type(factory).__name__}: {unit.describe()} + {tower.describe()}")

class Fort:
    def __init__(self):
        self.parts = []

    def add(self, part):
        self.parts.append(part)

    def __str__(self):
        return "Fort[" + ", ".join(self.parts) + "]"

class FortBuilder:
    def __init__(self):
        self._fort = Fort()

    def reset(self):
        self._fort = Fort()
        return self

    def walls(self):
        self._fort.add("walls")
        return self

    def towers(self):
        self._fort.add("towers")
        return self

    def cannons(self):
        self._fort.add("cannons")
        return self

    def build(self):
        return self._fort

class Engineer:
    def __init__(self, builder):
        self._builder = builder

    def build_small_fort(self):
        return self._builder.reset().walls().towers().build()

    def build_big_fort(self):
        return self._builder.reset().walls().towers().cannons().build()

#demo =====================================================================

def main():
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
