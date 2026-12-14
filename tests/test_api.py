import os
import pytest

os.environ["LIBRARY_DB"] = "test_library.db"

import app as library_app
import loans

KEY = {"X-API-Key": "kalvi-dev-key"}


@pytest.fixture
def client():
    library_app.init_db()
    return library_app.app.test_client()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_due_date_is_14_days_later():
    assert loans.due_date("2026-12-06") == "2026-12-20"

def create_test_member():
    db = library_app.get_db()

    try:
        cursor = db.execute(
            """
            INSERT INTO members (name, phone, joined_on)
            VALUES (?, ?, ?)
            """,
            ("Test Member", "9990000001", "2026-12-01")
        )
        db.commit()
        return cursor.lastrowid
    finally:
        db.close()


def test_borrow_book_successfully(client):
    member_id = create_test_member()

    response = client.post(
        "/loans",
        headers=KEY,
        json={
            "book_id": 2,
            "member_id": member_id,
            "borrowed_on": "2026-12-06"
        }
    )

    assert response.status_code == 201
    assert response.get_json()["due_on"] == "2026-12-20"


def test_borrow_unavailable_book(client):
    member_id = create_test_member()

    response = client.post(
        "/loans",
        headers=KEY,
        json={
            "book_id": 7,
            "member_id": member_id,
            "borrowed_on": "2026-12-06"
        }
    )

    assert response.status_code == 409


def test_member_cannot_borrow_more_than_three_books(client):
    member_id = create_test_member()

    for _ in range(3):
        response = client.post(
            "/loans",
            headers=KEY,
            json={
                "book_id": 2,
                "member_id": member_id,
                "borrowed_on": "2026-12-06"
            }
        )
        assert response.status_code == 201

    response = client.post(
        "/loans",
        headers=KEY,
        json={
            "book_id": 2,
            "member_id": member_id,
            "borrowed_on": "2026-12-06"
        }
    )

    assert response.status_code == 409


def test_return_book_and_calculate_fine(client):
    member_id = create_test_member()

    borrowed = client.post(
        "/loans",
        headers=KEY,
        json={
            "book_id": 2,
            "member_id": member_id,
            "borrowed_on": "2026-12-06"
        }
    )

    loan_id = borrowed.get_json()["id"]

    response = client.post(
        f"/loans/{loan_id}/return",
        headers=KEY,
        json={"returned_on": "2026-12-25"}
    )

    assert response.status_code == 200
    assert response.get_json()["fine"] == 10


def test_cannot_return_book_twice(client):
    member_id = create_test_member()

    borrowed = client.post(
        "/loans",
        headers=KEY,
        json={
            "book_id": 2,
            "member_id": member_id,
            "borrowed_on": "2026-12-06"
        }
    )

    loan_id = borrowed.get_json()["id"]

    client.post(
        f"/loans/{loan_id}/return",
        headers=KEY,
        json={"returned_on": "2026-12-20"}
    )

    response = client.post(
        f"/loans/{loan_id}/return",
        headers=KEY,
        json={"returned_on": "2026-12-21"}
    )

    assert response.status_code == 409


def test_member_summary(client):
    member_id = create_test_member()

    borrowed = client.post(
        "/loans",
        headers=KEY,
        json={
            "book_id": 2,
            "member_id": member_id,
            "borrowed_on": "2026-12-06"
        }
    )

    loan_id = borrowed.get_json()["id"]

    response = client.get(
        f"/members/{member_id}/summary?today=2026-12-25"
    )

    assert response.status_code == 200
    assert response.get_json()["active_loans"] == 1
    assert response.get_json()["overdue_loans"] == 1

    client.post(
        f"/loans/{loan_id}/return",
        headers=KEY,
        json={"returned_on": "2026-12-25"}
    )


def test_member_summary_missing_member(client):
    response = client.get("/members/9999/summary")

    assert response.status_code == 404


def test_borrow_invalid_date(client):
    member_id = create_test_member()

    response = client.post(
        "/loans",
        headers=KEY,
        json={
            "book_id": 2,
            "member_id": member_id,
            "borrowed_on": "invalid-date"
        }
    )

    assert response.status_code == 400
