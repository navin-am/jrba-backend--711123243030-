from datetime import date, timedelta

LOAN_DAYS = 14
FINE_PER_DAY = 2
MAX_FINE = 100
MAX_ACTIVE_LOANS = 3


def due_date(borrowed_on):
    """Return the due date for a book."""
    borrowed = date.fromisoformat(borrowed_on)
    return str(borrowed + timedelta(days=LOAN_DAYS))


def days_late(due_on, returned_on):
    """Return how many days after the due date the book came back."""
    due = date.fromisoformat(due_on)
    returned = date.fromisoformat(returned_on)
    late = (returned -due).days

    if late < 0:
        late = 0

    return late


def calculate_fine(due_on, returned_on):
    """Return the fine in rupees for one loan."""
    late = days_late(due_on, returned_on)
    fine = late * FINE_PER_DAY

    if fine > MAX_FINE:
        fine = MAX_FINE

    return fine


def can_borrow(active_loans):
    """Check whether a member can borrow another book."""
    return active_loans < MAX_ACTIVE_LOANS


def is_overdue(due_on, returned_on, today):
    """Check whether a book is overdue."""
    if returned_on is None:
        due = date.fromisoformat(due_on)
        current_date = date.fromisoformat(today)
        return current_date > due

    return False

def member_summary(loans, today):
    """Calculate a member's loan summary."""
    active = 0
    overdue = 0
    total_fine = 0

    for loan in loans:
        if loan["returned_on"] is None:
            active += 1

        if is_overdue(loan["due_on"], loan["returned_on"], today):
            overdue += 1

        total_fine += loan["fine"]

    return {
        "active_loans": active,
        "overdue_loans": overdue,
        "total_fine": total_fine
    }