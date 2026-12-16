from src.services.leave_service import calendar, day, owner


def get_calendar(employee_id, start_date, end_date):
    owner(employee_id)

    return calendar(
        day(start_date),
        day(end_date),
    )