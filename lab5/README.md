# Лабораторная работа №5 — Структурные паттерны

## Что надо было сделать

Реализовать три структурных паттерна:

- Прокси (Proxy)
- Мост (Bridge)
- Адаптер (Adapter)

## Что получилось

Все три примера — из той же игры. Лежат в `main.py`, у каждого свой
заголовок `===`.

| Паттерн | Где применён | Что делает |
| --- | --- | --- |
| Прокси | `ControlProxy` | не даёт командовать чужими юнитами |
| Мост | `Weapon` + `Effect` | отделяет оружие от эффекта |
| Адаптер | `DragonAdapter` | подключает чужой класс к нашему интерфейсу |

## 1. Прокси

**Проблема.** Команда `move()` должна выполняться только для своих юнитов.
Если проверку писать в каждом месте, где вызывается перемещение, её
забудут добавить.

**Решение.** Поставить между вызывающим кодом и настоящим объектом
посредника с тем же интерфейсом. Он проверяет права и, если всё хорошо,
передаёт вызов дальше.

```python
class ControlProxy(UnitControl):
    def __init__(self, unit: Unit, player: str) -> None:
        self._unit = unit
        self._player = player
        self._real = RealUnitControl(unit)

    def move(self, x: int, y: int) -> None:
        if self._unit.owner != self._player:
            print(f"    access denied: {self._unit} does not belong to {self._player}")
            return
        self._real.move(x, y)
```

Вызывающий код работает с типом `UnitControl` и не знает, прокси перед
ним или настоящий объект:

```text
controlling Archer(player_1):
  Archer(player_1) moved to (3, 4)
controlling Knight(player_2):
  access denied: Knight(player_2) does not belong to player_1
```

## 2. Мост

**Проблема.** Есть оружие (меч, лук) и есть эффект (огонь, лёд). Без моста
пришлось бы делать отдельный класс на каждую комбинацию: «огненный меч»,
«ледяной меч», «огненный лук», «ледяной лук». Два вида оружия и два
эффекта дают четыре класса, а при добавлении третьего эффекта — ещё три.

**Решение.** Разделить две независимые иерархии и связать их композицией:
оружие хранит ссылку на эффект.

```python
class Weapon(ABC):
    def __init__(self, effect: Effect) -> None:
        self._effect = effect          # вот она, «перекладина» моста

    @abstractmethod
    def base_damage(self) -> int: ...

    def hit(self) -> str:
        return self._effect.describe(self.base_damage())
```

Теперь комбинаций четыре, а классов — четыре (два оружия + два эффекта),
и добавление нового эффекта требует всего одного класса:

```text
Sword + FireEffect -> 20 fire damage (+ burn)
Bow   + FireEffect -> 15 fire damage (+ burn)
Sword + IceEffect  -> 20 ice damage (+ slow)
Bow   + IceEffect  -> 15 ice damage (+ slow)
```

## 3. Адаптер

**Проблема.** Есть сторонняя библиотека с классом `DragonAPI`. Он умеет
атаковать, но метод называется `spit_fire(target_name, power)`, а вся
наша система работает с интерфейсом `Attacker.attack(target)`. Менять
чужой код нельзя — он, например, ставится из пакетного менеджера.

**Решение.** Обернуть чужой класс в переходник, который реализует наш
интерфейс и внутри переводит вызов в понятный дракону формат.

```python
class DragonAdapter(Attacker):
    def __init__(self, dragon: DragonAPI, power: int) -> None:
        self._dragon = dragon
        self._power = power

    def attack(self, target: Unit) -> None:
        self._dragon.spit_fire(target.name, self._power)
```

Функция, которая отдаёт приказы, ничего не знает про дракона:

```python
def order_attack(attacker: Attacker, target: Unit) -> None:
    attacker.attack(target)
```

```text
attacking Orc(enemy):
  dragon breathes fire on Orc for 50 damage
```

## Что выводит программа

```text
=== 1. Proxy ===
  controlling Archer(player_1):
    Archer(player_1) moved to (3, 4)
  controlling Knight(player_2):
    access denied: Knight(player_2) does not belong to player_1

=== 2. Bridge ===
  Sword + FireEffect -> 20 fire damage (+ burn)
  Bow   + FireEffect -> 15 fire damage (+ burn)
  Sword + IceEffect  -> 20 ice damage (+ slow)
  Bow   + IceEffect  -> 15 ice damage (+ slow)

=== 3. Adapter ===
  attacking Orc(enemy):
    dragon breathes fire on Orc for 50 damage
```

![Результат запуска](img/laba5-run.png)

## Итог

Все три паттерна решают одну задачу: встроить чужое или неудобное в
свою систему, не меняя ни то, ни другое. Прокси вставляет проверку между
вызовом и объектом, сохраняя интерфейс. Мост заменяет разрастание классов
композицией двух независимых иерархий. Адаптер переводит один интерфейс
в другой, чтобы старый код продолжал работать.
