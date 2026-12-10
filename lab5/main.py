from abc import ABC, abstractmethod

class Unit:
    def __init__(self, name, owner):
        self.name = name
        self.owner = owner
        self.x = 0
        self.y = 0

    def __str__(self):
        return f"{self.name}({self.owner})"

# 1. Proxy (Заместитель)

class UnitControl(ABC):
    @abstractmethod
    def move(self, x, y):
        ...

class RealUnitControl(UnitControl):
    def __init__(self, unit):
        self._unit = unit

    def move(self, x, y):
        self._unit.x = x
        self._unit.y = y
        print(f"    {self._unit} moved to ({x}, {y})")

class ControlProxy(UnitControl):
    def __init__(self, unit, player):
        self._unit = unit
        self._player = player
        self._real = RealUnitControl(unit)

    def move(self, x, y):
        if self._unit.owner != self._player:
            print(f"    access denied: {self._unit} does not belong to {self._player}")
            return
        self._real.move(x, y)

# 2. Bridge (Мост)

class Effect(ABC):
    @abstractmethod
    def describe(self, base_damage):
        ...

class FireEffect(Effect):
    def describe(self, base_damage):
        return f"{base_damage} fire damage (+ burn)"

class IceEffect(Effect):
    def describe(self, base_damage):
        return f"{base_damage} ice damage (+ slow)"

class Weapon(ABC):
    def __init__(self, effect):
        self._effect = effect

    @abstractmethod
    def base_damage(self):
        ...

    def hit(self):
        return self._effect.describe(self.base_damage())

class Sword(Weapon):
    def base_damage(self):
        return 20

class Bow(Weapon):
    def base_damage(self):
        return 15

# 3. Adapter (Адаптер)

class Attacker(ABC):
    @abstractmethod
    def attack(self, target):
        ...

class DragonAPI:
    def spit_fire(self, target_name, power):
        print(f"    dragon breathes fire on {target_name} for {power} damage")

class DragonAdapter(Attacker):
    def __init__(self, dragon, power):
        self._dragon = dragon
        self._power = power

    def attack(self, target):
        # attack(target) -> spit_fire(name, power)
        self._dragon.spit_fire(target.name, self._power)

def order_attack(attacker, target):
    attacker.attack(target)

# demo

def main():
    print("=== 1. Proxy ===")
    my_archer = Unit("Archer", owner="player_1")
    enemy_knight = Unit("Knight", owner="player_2")

    control = ControlProxy(my_archer, player="player_1")
    print(f"  controlling {my_archer}:")
    control.move(3, 4)

    control_enemy = ControlProxy(enemy_knight, player="player_1")
    print(f"  controlling {enemy_knight}:")
    control_enemy.move(3, 4)

    print("\n=== 2. Bridge ===")
    effects = [FireEffect(), IceEffect()]
    for effect in effects:
        for weapon in (Sword(effect), Bow(effect)):
            print(f"  {type(weapon).__name__:<5} + {type(effect).__name__:<10} -> {weapon.hit()}")

    print("\n=== 3. Adapter ===")
    target = Unit("Orc", owner="enemy")
    dragon = DragonAdapter(DragonAPI(), power=50)

    print(f"  attacking {target}:")
    order_attack(dragon, target)

if __name__ == "__main__":
    main()