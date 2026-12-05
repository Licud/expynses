import uuid

from decimal import Decimal
from datetime import date
from collections.abc import Iterable

from sqlalchemy import func, select, extract, Select
from sqlalchemy.orm import joinedload

from expynses.contracts.expenses import TypeMonthTotalDto
from expynses.contracts.expenses_types import ExpenseTypeDto
from expynses.contracts.expenses import ExpenseDto, ExpenseFilterDto, NewExpenseDto, RepeatExpenseDto, UpdateExpenseDto
from expynses.db.expense_types import list_expense_types
from expynses.contracts.totals import MonthTotalDto

from ._engine import get_session
from ._models import Expense, ExpenseType


def add_expense(
    new_expense: NewExpenseDto
) -> uuid.UUID:
    
    price_pence=round(new_expense.price * 100)

    expense = Expense(
        date=new_expense.date,
        price_pence=price_pence,
        notes=new_expense.notes,
        is_credit=new_expense.is_credit,
        expense_type_id=new_expense.expense_type_id,
    )

    with get_session() as session:
        session.add(expense)
        session.commit()
        return expense.id


def list_expenses(filter: ExpenseFilterDto) -> Iterable[ExpenseDto]:

    with get_session() as session:
        query = select(Expense).options(joinedload(Expense.expense_type))
       
        query = _apply_filter(query, filter)

        query = query.order_by(Expense.date.desc())
        expenses = session.scalars(query).all()

    return [
        ExpenseDto(
            id=expense.id,
            date=expense.date,
            price=Decimal(expense.price_pence) / 100,
            notes=expense.notes,
            is_credit=expense.is_credit,
            expense_type=ExpenseTypeDto(id=expense.expense_type_id,
                            name= expense.expense_type.name ),
        )
        for expense in expenses
    ]


def delete_expense(expense_id: uuid.UUID) -> None:

    with get_session() as session:
        expense = session.get(Expense, expense_id)
        if expense is not None:
            session.delete(expense)
            session.commit()


def update_expense(expense_id: uuid.UUID, update_expense: UpdateExpenseDto) -> None:

    with get_session() as session:
        expense = session.get(Expense, expense_id)
        if expense is not None:
            expense.date = update_expense.date
            expense.price_pence = round(update_expense.price * 100)
            expense.notes = update_expense.notes
            expense.is_credit = update_expense.is_credit
            expense.expense_type_id = update_expense.expense_type_id
            session.commit()            


def total_expenses(filter: ExpenseFilterDto) -> Decimal:

    with get_session() as session:
        query = select(func.coalesce(func.sum(Expense.price_pence), 0))

        query = _apply_filter(query, filter)

        total = session.scalars(query).one()

    return Decimal(total) / 100


def total_year_expenses(year: int, is_credit: bool) -> Iterable[MonthTotalDto]:

    with get_session() as session:
        month = extract("month", Expense.date).label("month")

        query = (
            select(month, func.coalesce(func.sum(Expense.price_pence), 0).label("total"))
            .where(Expense.date >= date(year, 1, 1), Expense.date < date(year + 1, 1, 1))
            .where(Expense.is_credit == is_credit)
            .group_by(month)
            .order_by(month)
        )

        rows = session.execute(query).all()

    totals = {}

    for row in rows:
        totals[row.month] = row.total

    for month in range(1, 13):
        total_as_decimal = Decimal(totals.get(month, 0)) / 100
        yield MonthTotalDto(month=month, total=total_as_decimal)


def total_expenses_by_type(filter: ExpenseFilterDto) -> Iterable[TypeMonthTotalDto]:

    with get_session() as session:
        month = extract("month", Expense.date)
        year = extract("year", Expense.date)

        query = select(Expense.expense_type_id.label('expense_type_id'), 
                       ExpenseType.name.label('expense_type_name'),
                       month.label('month'),
                       year.label('year'),
                       func.coalesce(func.sum(Expense.price_pence), 0).label('total'))

        query = query.join(ExpenseType, ExpenseType.id == Expense.expense_type_id)

        query = _apply_filter(query, filter)

        query = query.group_by(Expense.expense_type_id).group_by(year).group_by(month)

        query_result = session.execute(query).all()

    return [
        TypeMonthTotalDto(
            expense_type=ExpenseTypeDto(id=result.expense_type_id,
                                        name= result.expense_type_name ),
            month=date(result.year, result.month, 1),
            total=Decimal(result.total) / 100
        ) for result in query_result
    ]


def get_repeating_expenses(filter: ExpenseFilterDto, minimum: int, take: int) -> Iterable[RepeatExpenseDto]:
    
    with get_session() as session:

        note_column = func.min(func.trim(Expense.notes)).label('note')
        count_column = func.count(Expense.id).label('count')
        total_column = func.coalesce(func.sum(Expense.price_pence), 0).label('total')

        query = select(
                note_column,
                count_column,
                total_column)

        query = _apply_filter(query, filter)
        query = query.where(func.trim(Expense.notes) != '')
        query = query.group_by(func.lower(func.trim(Expense.notes)))
        query = query.having(count_column >= minimum)
        query = query.order_by(total_column.desc())
        query = query.limit(take)

        query_result = session.execute(query).all()
    
    return [
        RepeatExpenseDto(
            count=result.count,
            note=result.note,
            total=Decimal(result.total) / 100
        ) for result in query_result
    ]


def get_biggest_expenses(filter: ExpenseFilterDto, take: int) -> Iterable[ExpenseDto]:

    with get_session() as session:
        query = select(Expense)

        query = _apply_filter(query, filter)

        query = query.order_by(Expense.price_pence.desc())
        query = query.limit(take)

        expenses = session.scalars(query).all()

    types_by_id = {et.id: et for et in list_expense_types()}

    return [
        ExpenseDto(
            id=expense.id,
            date=expense.date,
            price=Decimal(expense.price_pence) / 100,
            notes=expense.notes,
            is_credit=expense.is_credit,
            expense_type=types_by_id[expense.expense_type_id],
        )
        for expense in expenses
    ]


@staticmethod
def _apply_filter[t: Select](query: t, filter: ExpenseFilterDto) -> t:
    if filter.from_date is not None:
        query = query.where(Expense.date >= filter.from_date)
    if filter.to_date is not None:
        query = query.where(Expense.date <= filter.to_date)
    if filter.is_credit is not None:
        query = query.where(Expense.is_credit == filter.is_credit)
    if filter.id is not None:
        query = query.where(Expense.id == filter.id)

    return query
    