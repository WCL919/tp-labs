# Лабораторная работа №3 — Порождающие паттерны

## Что надо было сделать

Реализовать четыре порождающих паттерна:

- Singleton (Одиночка)
- Factory Method (Фабричный метод)
- Abstract Factory (Абстрактная фабрика)
- Builder (Строитель)

Язык и примеры — любые. Я взял ту же игру, что и во второй лабе, чтобы
все примеры были про одно и то же и выглядели как части одного проекта.

## Что получилось

Все четыре примера лежат в `main.py`, у каждого свой заголовок `===`:

| Паттерн | Где применён | Что даёт |
| --- | --- | --- |
| Singleton | `GameConfig` | настройки игры существуют в одном экземпляре |
| Factory Method | `Barracks` | каждый вид казарм производит свой юнит |
| Abstract Factory | `ArmyFactory` | целый набор: юнит + башня одного народа |
| Builder | `FortBuilder` + `Engineer` | крепость собирается по шагам |

## 1. Singleton

**Задача:** настройки игры (сложность, размер карты) должны быть одни на
всю программу. Если каждый модуль создаст свой `GameConfig`, они начнут
жить отдельно и настройки разъедутся.

**Решение:** перехватить создание объекта в `__new__` и запомнить первый
экземпляр.

```python
class GameConfig:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.difficulty = "normal"
            cls._instance.map_size = 64
        return cls._instance
```

`__new__` вызывается раньше `__init__`, поэтому именно там можно подменить
создание объекта. Первый вызов создаёт объект и кладёт его в `_instance`,
все следующие просто возвращают его же.

В выводе это видно:

```text
config_a is config_b: True
after change, config_b.difficulty = hard
```

Поменял сложность через `config_a` — она поменялась и в `config_b`, потому
что это буквально один и тот же объект.

## 2. Factory Method

**Задача:** казармы должны производить юнитов, но лучник и рыцарь
создаются по-разному. Если написать в одном методе `if type == "archer"`,
то при добавлении нового юнита придётся править этот метод — а он общий.

**Решение:** объявить в базовом классе абстрактный метод `create_unit()`,
а конкретный вид юнита определить в наследниках.

```python
class Barracks(ABC):
    @abstractmethod
    def create_unit(self) -> Unit: ...

class ArcherBarracks(Barracks):
    def create_unit(self) -> Unit:
        return Archer()

class KnightBarracks(Barracks):
    def create_unit(self) -> Unit:
        return Knight()
```

Код, который пользуется казармами, работает с типом `Barracks` и не знает,
что именно внутри:

```text
ArcherBarracks -> Archer (hp=80, dmg=15)
KnightBarracks -> Knight (hp=150, dmg=25)
```

## 3. Abstract Factory

**Задача:** юниты и башни бывают «эльфийские» и «орочьи», и смешивать их
нельзя — эльфийский лучник не должен строиться рядом с орочьей башней.

**Решение:** фабрика, которая создаёт не один продукт, а целую семью,
и гарантирует, что все продукты совместимы.

```python
class ArmyFactory(ABC):
    @abstractmethod
    def create_unit(self) -> Unit: ...

    @abstractmethod
    def create_tower(self) -> Tower: ...

class ElfFactory(ArmyFactory):
    def create_unit(self) -> Unit:
        return ElfArcher()

    def create_tower(self) -> Tower:
        return ElfTower()
```

Функция `build_army()` принимает абстрактную фабрику и не знает, какой
народ ей достался:

```text
ElfFactory: Elf Archer (hp=70, dmg=18) + Elven Tower (hp=200)
OrcFactory: Orc Archer (hp=90, dmg=12) + Orcish Tower (hp=260)
```

**Чем отличается от Factory Method.** Это самый частый вопрос, поэтому
отдельно: Factory Method создаёт **один** продукт и решает, какого он
типа. Abstract Factory создаёт **несколько** продуктов, и они должны
быть из одного набора. Первый — про «какой подкласс», второй — про
«какое семейство».

## 4. Builder

**Задача:** крепость состоит из частей (стены, башни, пушки), и набор
частей бывает разный. Если делать это конструктором с десятью
параметрами, получится нечитаемо.

**Решение:** разделить «в каком порядке собирать» и «как собирать».

- `FortBuilder` умеет добавлять отдельные части;
- `Engineer` (директор) знает готовые рецепты: маленькая крепость и
  большая.

```python
class FortBuilder:
    def walls(self):
        self._fort.add("walls")
        return self

    def towers(self):
        self._fort.add("towers")
        return self

    def build(self) -> Fort:
        return self._fort


class Engineer:
    def build_big_fort(self) -> Fort:
        return self._builder.reset().walls().towers().cannons().build()
```

Методы возвращают `self`, поэтому их можно выстраивать в цепочку. `reset()`
нужен, чтобы части предыдущей крепости не попали в следующую.

```text
small: Fort[walls, towers]
big:   Fort[walls, towers, cannons]
```

## Что выводит программа

```text
=== 1. Singleton ===
  config_a is config_b: True
  after change, config_b.difficulty = hard

=== 2. Factory Method ===
  ArcherBarracks -> Archer (hp=80, dmg=15)
  KnightBarracks -> Knight (hp=150, dmg=25)

=== 3. Abstract Factory ===
  ElfFactory: Elf Archer (hp=70, dmg=18) + Elven Tower (hp=200)
  OrcFactory: Orc Archer (hp=90, dmg=12) + Orcish Tower (hp=260)

=== 4. Builder ===
  small: Fort[walls, towers]
  big:   Fort[walls, towers, cannons]
```

![Результат запуска](img/laba3-run.png)

## Итог

Все четыре паттерна решают одну и ту же проблему с разных сторон: убирают
из кода жёстко прописанные решения. Singleton убирает возможность создать
второй экземпляр, Factory Method и Abstract Factory убирают `if` на тип
объекта, Builder убирает конструктор с кучей параметров. В каждом случае
вызывающий код перестаёт знать лишнее и начинает зависеть от абстракции,
а не от конкретного класса.
