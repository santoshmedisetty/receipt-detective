from ast import List
from dataclasses import dataclass
from pydantic import BaseModel
from typing import Literal

Category = Literal["Groceries", "Eating out", "Home", "Transport", "Subscriptions", "Health", "Shopping", "Other"]

class Expense(BaseModel):
    store: str
    date: str
    total_cents: int | None
    category: Category

class ExpenseList(BaseModel):
    expenses: list[Expense]


class Item(BaseModel):
    name: str
    quantity: int
    line_total_in_cents: int


class Receipt(BaseModel):
    store: str
    date: str | None
    category: Category
    items: list[Item]
    subtotal_cents: int | None
    tax_cents: int
    total_cents: int | None

    def add_up_items(self):
        total = 0
        for item in self.items:
            total = total + item.line_total_in_cents
        return total

    def check(self):
        problems = []

        items_total = self.add_up_items()
        if self.subtotal_cents is None:
            problems.append("Can't read the subtotal")
        elif items_total != self.subtotal_cents:
            problems.append(f"Items add up to {items_total}, but subtotal says {self.subtotal_cents}")

        if self.total_cents is None:
            problems.append("Can't read the total cents")
        elif self.subtotal_cents is not None and self.subtotal_cents + self.tax_cents != self.total_cents:
            problems.append(f"Subtotal plus tax does not match the total of {self.total_cents}")
        return problems

if __name__ == "__main__":
    bread = Item(name="bread", quantity=1, line_total_in_cents=399)
    milk = Item(name="milk", quantity=1, line_total_in_cents=782)

    walmart = Receipt(
        store="walmart",
        date="2026-12-26",
        category="Groceries",
        items=[bread, milk],
        subtotal_cents=1127,
        tax_cents=0,
        total_cents=1127
    )

    print(walmart.check())