# Лабораторная работа №4 — Поведенческие паттерны

## Что надо было сделать

Реализовать три поведенческих паттерна:

- Стратегия (Strategy)
- Цепочка обязанностей (Chain of Responsibility)
- Итератор (Iterator)

## Что получилось

Все три примера — про одно и то же: бой в пошаговой стратегии.
Лежат в одном файле `main.py`, у каждого свой заголовок `===`.

| Паттерн | Где применён | Какую проблему решает |
| --- | --- | --- |
| Strategy | `DamageStrategy` + `Fighter` | убирает `if` на режим атаки |
| Chain of Responsibility | `DodgeHandler` → `ArmorHandler` → `HpHandler` | разбивает расчёт урона на независимые шаги |
| Iterator | `Army` + `ArmyIterator` | даёт обход коллекции, не показывая её устройство |

## 1. Стратегия

**Проблема.** У атаки бывают режимы: обычная, критическая, пробивающая. Если
писать это внутри `attack()`, получится так:

```python
if mode == "normal":
    return base
elif mode == "critical":
    return base * 2
elif mode == "piercing":
    return base + 10
```

Каждый новый режим — правка метода, который вообще-то не должен знать
про все режимы сразу.

**Решение.** Вынести расчёт в отдельный объект-стратегию. Юнит хранит
ссылку на стратегию и просто вызывает `calculate()`.

```python
class DamageStrategy(ABC):
    @abstractmethod
    def calculate(self, base_damage: int) -> int: ...

class CriticalDamage(DamageStrategy):
    def calculate(self, base_damage: int) -> int:
        return base_damage * 2


class Fighter(Unit):
    def set_strategy(self, strategy: DamageStrategy) -> None:
        self._strategy = strategy

    def attack(self, base_damage: int) -> int:
        return self._strategy.calculate(base_damage)
```

Стратегию можно менять на ходу, не пересоздавая юнита:

```text
base damage = 15
NormalDamage     -> 15
CriticalDamage   -> 30
PiercingDamage   -> 25
```

## 2. Цепочка обязанностей

**Проблема.** Урон проходит несколько проверок: сначала уклонение, потом броня,
потом здоровье. Если написать это одной функцией, она вырастет и её будет
трудно менять — захочешь вставить «щит» между бронёй и здоровьем,
и придётся лезть в середину.

**Решение.** Каждая проверка — отдельный обработчик со ссылкой на
следующий. Каждый либо «съедает» урон, либо передаёт дальше.

```python
class DamageHandler(ABC):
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
```

Собирается цепочка в одном месте:

```python
dodge.set_next(armor).set_next(hp)
```

Вывод показывает, как один и тот же удар проходит по-разному — во второй
раз сработало уклонение, и до брони урон уже не дошёл:

```text
attack #1 (30 damage):
  armor 5: 30 -> 25
  hp: Defender took 25, now 75
attack #2 (30 damage):
  dodge: Defender avoided the hit
attack #3 (30 damage):
  armor 5: 30 -> 25
  hp: Defender took 25, now 50
```

**Важно:** отправитель урона не знает, из скольких звеньев состоит цепочка
и какие они. Он просто вызывает `handle()` у первого.

## 3. Итератор

**Проблема.** Армия хранит юнитов внутри себя. Если дать наружу сам список,
любой код сможет его менять, и армия перестанет контролировать своё
состояние.

**Решение.** Дать наружу не список, а объект-итератор, который умеет
только «дай следующий элемент».

```python
class ArmyIterator:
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
    def __iter__(self) -> ArmyIterator:
        return ArmyIterator(self._units)
```

Снаружи достаточно `for unit in army` — как устроена армия внутри, не
видно:

```text
units in army:
  Archer(hp=80)
  Knight(hp=150)
  Mage(hp=60)
second pass:
  Archer
  Knight
  Mage
```

Каждый `for` создаёт новый итератор, поэтому второй проход начинается
с начала — это видно в выводе.

## Что выводит программа

```text
=== 1. Strategy ===
  base damage = 15
  NormalDamage     -> 15
  CriticalDamage   -> 30
  PiercingDamage   -> 25

=== 2. Chain of Responsibility ===
  attack #1 (30 damage):
    armor 5: 30 -> 25
    hp: Defender took 25, now 75
  attack #2 (30 damage):
    dodge: Defender avoided the hit
  attack #3 (30 damage):
    armor 5: 30 -> 25
    hp: Defender took 25, now 50
  result: Defender(hp=50)

=== 3. Iterator ===
  units in army:
    Archer(hp=80)
    Knight(hp=150)
    Mage(hp=60)
  second pass:
    Archer
    Knight
    Mage
```

![Результат запуска](img/laba4-run.png)

## Итог

Все три паттерна убирают жёсткие связи. Стратегия отвязывает алгоритм от
класса, который им пользуется: юнит не знает формулу, он знает только,
что у стратегии есть `calculate()`. Цепочка отвязывает звенья друг от
друга: чтобы добавить новую проверку, не нужно трогать остальные.
Итератор отвязывает обход коллекции от её внутреннего устройства.
