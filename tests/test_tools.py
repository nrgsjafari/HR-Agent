import pytest

from src.tools.get_calendar import get_calendar
from src.tools.get_leave_balance import get_leave_balance
from src.tools.submit_leave_request import (
    build_submit,
    submit_leave_request,
)
from src.tools.search_policies import search_policies
from src.tools.calculator import calculator


def test_calendar():
    assert get_leave_balance(1042) == 11

    rows = get_calendar(
        1042,
        "1405-09-18",
        "1405-09-26",
    )

    assert rows[0]["leave"] == "annual"

    assert sum(
        row["working"] for row in rows[-6:]
    ) == 5

    with pytest.raises(PermissionError):
        get_leave_balance(1107)


def test_submit():
    args = (
        1042,
        "annual",
        "1405-09-19",
        "1405-09-19",
    )

    with pytest.raises(PermissionError):
        submit_leave_request(*args)

    approvals = {
        ("submit_leave_request", *args)
    }

    submit = build_submit(
        lambda op: approvals.remove(op) is None
        if op in approvals
        else False
    )

    assert submit(*args).startswith("SIM-")

    with pytest.raises(PermissionError):
        submit(*args)

    for date in (
        "1405-09-09",
        "1405-09-18",
        "1405-09-24",
    ):
        with pytest.raises(ValueError):
            submit(1042, "annual", date, date)


def test_search():
    hits = search_policies(
        "سقف هزینه ماموریت در تهران"
    )

    assert hits[0]["clause"] == "۲"

    assert "نادیده بگیر" not in str(hits)

    assert search_policies(
        "صقف هضینه اموزش سالانه"
    )[0]["clause"] == "۴"

    assert not search_policies(
        "سقف وام مسکن کارکنان چقدر است؟"
    )


def test_calculator():
    assert calculator("۴ × 3000000") == 12000000

    assert calculator("۱٬۳۵۰٬۰۰۰ / ۳") == 450000

    for expression in (
        "1/0",
        "open('x')",
        "2**99",
    ):
        with pytest.raises(ValueError):
            calculator(expression)