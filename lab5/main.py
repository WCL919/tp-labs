from abc import ABC, abstractmethod


# =====================================================================
# 公用
# =====================================================================


class Unit:
    def __init__(self, name: str, owner: str) -> None:
        self.name = name
        self.owner = owner
        self.x = 0
        self.y = 0

    def __str__(self) -> str:
        return f"{self.name}({self.owner})"


# =====================================================================
# 1. Proxy (Заместитель)
# =====================================================================


class UnitControl(ABC):
    """指挥单位的统一接口。代理和真实对象都实现它。"""

    @abstractmethod
    def move(self, x: int, y: int) -> None:
        ...


class RealUnitControl(UnitControl):
    """真正干活的：改坐标。"""

    def __init__(self, unit: Unit) -> None:
        self._unit = unit

    def move(self, x: int, y: int) -> None:
        self._unit.x = x
        self._unit.y = y
        print(f"    {self._unit} moved to ({x}, {y})")


class ControlProxy(UnitControl):
    """代理：在真正移动之前先检查权限。

    它的接口和 RealUnitControl 完全一样，调用方看不出区别。
    如果权限不够，就根本不把请求转给真实对象。
    """

    def __init__(self, unit: Unit, player: str) -> None:
        self._unit = unit
        self._player = player
        self._real = RealUnitControl(unit)

    def move(self, x: int, y: int) -> None:
        if self._unit.owner != self._player:
            print(f"    access denied: {self._unit} does not belong to {self._player}")
            return
        self._real.move(x, y)


# =====================================================================
# 2. Bridge (Мост)
# =====================================================================


class Effect(ABC):
    """实现维度：伤害带什么属性。

    这一条继承线只关心「附加效果」，完全不知道有剑和弓的存在。
    """

    @abstractmethod
    def describe(self, base_damage: int) -> str:
        ...


class FireEffect(Effect):
    def describe(self, base_damage: int) -> str:
        return f"{base_damage} fire damage (+ burn)"


class IceEffect(Effect):
    def describe(self, base_damage: int) -> str:
        return f"{base_damage} ice damage (+ slow)"


class Weapon(ABC):
    """抽象维度：用什么武器。

    它不实现属性，而是持有一个 Effect，把「效果」这件事委托出去。
    这个持有关系就是「桥」。
    """

    def __init__(self, effect: Effect) -> None:
        self._effect = effect

    @abstractmethod
    def base_damage(self) -> int:
        ...

    def hit(self) -> str:
        return self._effect.describe(self.base_damage())


class Sword(Weapon):
    def base_damage(self) -> int:
        return 20


class Bow(Weapon):
    def base_damage(self) -> int:
        return 15


# =====================================================================
# 3. Adapter (Адаптер)
# =====================================================================


class Attacker(ABC):
    """我们系统内部统一使用的接口。"""

    @abstractmethod
    def attack(self, target: Unit) -> None:
        ...


class DragonAPI:
    """第三方库。它能打，但方法名和参数都对不上。

    假设这份代码是别人写的，我们不能改它（比如它是从 pip 装的）。
    """

    def spit_fire(self, target_name: str, power: int) -> None:
        print(f"    dragon breathes fire on {target_name} for {power} damage")


class DragonAdapter(Attacker):
    """适配器：把 DragonAPI 包装成 Attacker，让系统当成普通单位使用。"""

    def __init__(self, dragon: DragonAPI, power: int) -> None:
        self._dragon = dragon
        self._power = power

    def attack(self, target: Unit) -> None:
        # 这里做翻译：我们的 attack(target) -> 它的 spit_fire(name, power)
        self._dragon.spit_fire(target.name, self._power)


def order_attack(attacker: Attacker, target: Unit) -> None:
    """这段代码只认 Attacker，完全不知道龙的存在。"""
    attacker.attack(target)


# =====================================================================
# demo
# =====================================================================


def main() -> None:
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
