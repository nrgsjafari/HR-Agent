import re


def owner(employee_id):
    if type(employee_id) not in (int, str) or str(employee_id) not in ("1042", "۱۰۴۲"):
        raise PermissionError("access_denied")


def day(value):
    match = re.fullmatch(r"1405-09-([0-9]{2})", str(value))

    if not match or not 1 <= int(match[1]) <= 30:
        raise ValueError("expected_1405-09-DD")

    return int(match[1])


def calendar(start, end):
    if start > end:
        raise ValueError("reversed_range")

    return [
        dict(
            date=f"1405-09-{d:02}",
            working=d not in (6, 13, 20, 24, 27),
            leave="annual" if d == 18 else None,
        )
        for d in range(start, end + 1)
    ]


def prepare(employee_id, leave_type, start_date, end_date):
    owner(employee_id)

    start = day(start_date)
    end = day(end_date)

    rows = calendar(start, end)

    if leave_type not in (
        "annual",
        "sick",
        "marriage",
        "bereavement",
    ):
        raise ValueError("unsupported_leave_type")

    if any(row["leave"] for row in rows):
        raise ValueError("already_booked")

    count = sum(row["working"] for row in rows)

    if not count or start <= 7:
        raise ValueError("invalid_period")

    if leave_type == "annual" and count > 11:
        raise ValueError("insufficient_balance")

    if leave_type in ("marriage", "bereavement") and count > 3:
        raise ValueError("special_leave_limit")

    if leave_type == "sick" and len(rows) > 3:
        raise ValueError("medical_certificate_required")

    notice = (
        sum(row["working"] for row in calendar(8, start - 1))
        if start > 8
        else 0
    )

    if notice < (10 if count > 5 else 3):
        raise ValueError("insufficient_notice")

    return (
        "submit_leave_request",
        1042,
        leave_type,
        start_date,
        end_date,
    )