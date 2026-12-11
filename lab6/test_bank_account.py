import unittest
from unittest.mock import Mock

from main import BankAccount


class TestBankAccount(unittest.TestCase):

    def setUp(self):
        self.account = BankAccount("ACC-1", 100)

    def test_initial_balance(self):
        self.assertEqual(self.account.getBalance(), 100)

    def test_deposit_adds_money(self):
        self.account.deposit(50)
        self.assertEqual(self.account.getBalance(), 150)

    def test_deposit_zero(self):
        with self.assertRaises(ValueError):
            self.account.deposit(0)

    def test_deposit_negative(self):
        with self.assertRaises(ValueError):
            self.account.deposit(-10)

    def test_withdraw_takes_money(self):
        self.account.withdraw(40)
        self.assertEqual(self.account.getBalance(), 60)

    def test_withdraw_all(self):
        self.account.withdraw(100)
        self.assertEqual(self.account.getBalance(), 0)

    def test_withdraw_too_much(self):
        with self.assertRaises(ValueError):
            self.account.withdraw(200)

    def test_withdraw_negative(self):
        with self.assertRaises(ValueError):
            self.account.withdraw(-5)

    def test_balance_does_not_change_after_error(self):
        try:
            self.account.withdraw(200)
        except ValueError:
            pass
        self.assertEqual(self.account.getBalance(), 100)


class TestNotifier(unittest.TestCase):

    def test_deposit_sends_sms(self):
        notifier = Mock()
        account = BankAccount("ACC-2", 0, notifier)
        account.deposit(50)
        notifier.send.assert_called_once_with("ACC-2: deposit 50")

    def test_withdraw_sends_sms(self):
        notifier = Mock()
        account = BankAccount("ACC-3", 100, notifier)
        account.withdraw(30)
        notifier.send.assert_called_once_with("ACC-3: withdraw 30")

    def test_no_notifier(self):
        # без notifier не должно падать
        account = BankAccount("ACC-4", 10)
        account.deposit(5)
        self.assertEqual(account.getBalance(), 15)


if __name__ == "__main__":
    unittest.main()