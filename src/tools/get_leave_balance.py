from src.services.leave_service import owner


def get_leave_balance(employee_id):
    owner(employee_id)
    return 11