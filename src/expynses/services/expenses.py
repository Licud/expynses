import uuid

import expynses.db.expenses as db_expenses
import expynses.contracts.expenses as expense_contracts

from collections.abc import Iterable
from datetime import date


def add_expense(
    new_expense: expense_contracts.NewExpenseDto
) -> uuid.UUID:
    return db_expenses.add_expense(new_expense)


def search_expenses(
    filter: expense_contracts.ExpenseFilterDto
) -> Iterable[expense_contracts.ExpenseDto]:
    return db_expenses.list_expenses(filter=filter)


def spending_by_type(from_date: date, to_date: date) -> Iterable[expense_contracts.TypeMonthTotalDto]:
    filter = expense_contracts.ExpenseFilterDto(
        from_date=from_date,
        to_date=to_date)
    
    return db_expenses.total_expenses_by_type(filter=filter)


def repeat_purchases(from_date: date, to_date: date, minimum: int = 3, take: int = 20
) -> Iterable[expense_contracts.RepeatExpenseDto]:
    filter = expense_contracts.ExpenseFilterDto(
        from_date=from_date,
        to_date=to_date)
    
    return db_expenses.get_repeating_expenses(filter=filter, minimum=minimum, take=take)


def top_expenses(from_date: date, to_date: date, take: int = 10) -> Iterable[expense_contracts.ExpenseDto]:
    
    filter = expense_contracts.ExpenseFilterDto(
        from_date=from_date,
        to_date=to_date
    )
    return db_expenses.get_biggest_expenses(filter=filter, take=take)


def update_expense(expense_id: uuid.UUID, update_expense: expense_contracts.UpdateExpenseDto) -> None:
    db_expenses.update_expense(expense_id=expense_id, update_expense=update_expense)


def delete_expense(expense_id: uuid.UUID) -> None:
    db_expenses.delete_expense(expense_id=expense_id)
