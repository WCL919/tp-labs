class BankAccount:
    def __init__(self, number, balance=0.0, notifier=None):
        self.number = number
        self.balance = balance
        self.notifier = notifier

    def getBalance(self):
        return self.balance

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

    def _notify(self, operation, amount):
        # нет notifier - ничего не шлём
        if self.notifier is not None:
            self.notifier.send(self.number + ": " + operation + " " + str(amount))


class SmsNotifier:
    def send(self, message):
        print("  sms:", message)


def main():
    account = BankAccount("ACC-1", 100, SmsNotifier())
    print("=== demo ===")
    print("start balance:", account.getBalance())

    account.deposit(50)
    print("after deposit 50:", account.getBalance())

    account.withdraw(30)
    print("after withdraw 30:", account.getBalance())

    try:
        account.withdraw(500)
    except ValueError as error:
        print("withdraw 500 -> error:", error)


if __name__ == "__main__":
    main()