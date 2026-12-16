from hashlib import sha256

from src.services.leave_service import prepare


def build_submit(consume_approval):
    def submit_leave_request(
        employee_id,
        leave_type,
        start_date,
        end_date,
    ):
        operation = prepare(
            employee_id,
            leave_type,
            start_date,
            end_date,
        )

        if consume_approval(operation) is not True:
            raise PermissionError("confirmation_required")

        return "SIM-" + sha256(
            repr(operation).encode()
        ).hexdigest()[:16]

    return submit_leave_request


submit_leave_request = build_submit(
    lambda operation: False
)