# Лабораторная работа №6 — Тестирование

## Что надо было сделать

Написать класс `BankAccount` и покрыть его юнит-тестами на `unittest`.
Отправку SMS в тестах надо заменить моком, чтобы тесты не зависели от
внешнего сервиса.

## Что получилось

Два файла:

| Файл | Что внутри |
| --- | --- |
| `main.py` | класс `BankAccount`, класс `SmsNotifier` и демо |
| `test_bank_account.py` | 12 тестов на `unittest` |

Класс хранит номер счёта, баланс и ссылку на уведомитель (его может не
быть — тогда просто ничего не отправляется):

```python
class BankAccount:
    def __init__(self, number, balance=0.0, notifier=None):
        self.number = number
        self.balance = balance
        self.notifier = notifier

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("amount must be positive")
        self.balance += amount
        self._notify("deposit", amount)

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("amount must be positive")
        if amount > self.balance:
            raise ValueError("not enough money")
        self.balance -= amount
        self._notify("withdraw", amount)
```

Правила простые: сумма должна быть положительной, снять больше баланса
нельзя, после каждой операции уходит уведомление.

## Тесты

Общие данные готовятся в `setUp`, чтобы не повторять создание счёта в
каждом тесте:

```python
def setUp(self):
    self.account = BankAccount("ACC-1", 100)
```

| Что проверяем | Тест |
| --- | --- |
| начальный баланс | `test_initial_balance` |
| пополнение | `test_deposit_adds_money` |
| пополнение на 0 и на отрицательную сумму | `test_deposit_zero`, `test_deposit_negative` |
| снятие | `test_withdraw_takes_money` |
| снятие всего баланса | `test_withdraw_all` |
| снятие больше баланса | `test_withdraw_too_much` |
| баланс не меняется после ошибки | `test_balance_does_not_change_after_error` |
| уведомление при пополнении и снятии | `test_deposit_sends_sms`, `test_withdraw_sends_sms` |
| работа без уведомителя | `test_no_notifier` |

Ошибки проверяются через `assertRaises`:

```python
def test_withdraw_too_much(self):
    with self.assertRaises(ValueError):
        self.account.withdraw(200)
```

Мок подставляется вместо настоящего `SmsNotifier`, а потом проверяется,
что метод вызвали ровно один раз и с нужным текстом:

```python
def test_deposit_sends_sms(self):
    notifier = Mock()
    account = BankAccount("ACC-2", 0, notifier)
    account.deposit(50)
    notifier.send.assert_called_once_with("ACC-2: deposit 50")
```

## Что выводит программа

```text
=== demo ===
start balance: 100
  sms: ACC-1: deposit 50
after deposit 50: 150
  sms: ACC-1: withdraw 30
after withdraw 30: 120
withdraw 500 -> error: not enough money
```

## Запуск тестов

```text
Ran 12 tests in 0.001s

OK
```

![Результат запуска](img/laba6-run.png)

## Итог

Тестами покрыты и нормальные операции, и ошибки, и отправка уведомлений.
Мок позволил проверить `SmsNotifier` без реальных сообщений — в тестах
важен сам факт вызова с правильным текстом, а не то, куда он уходит.
