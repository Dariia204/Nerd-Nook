from datetime import datetime, timezone
import sqlite3


ACTIVE_STATUSES = ("Reserved", "Active", "Overdue")

TRANSITIONS = {
    ("Reserved", "confirmPickup"): "Active",      # guard: [copy is intact]
    ("Reserved", "cancel"): "Cancelled",          # finding F1
    ("Reserved", "after(24 hours)"): "Cancelled",
    ("Active", "returnCopy"): "Returned",
    ("Active", "after(rentalDays)"): "Overdue",
    ("Overdue", "returnCopy"): "Returned",        # finding F2
}


class RentalError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def next_state(current_status: str, event: str, copy_intact: bool = True) -> str:
    if current_status == "Cancelled" and event == "cancel":
        return "Cancelled"

    if current_status == "Cancelled" and event == "confirmPickup":
        raise RentalError("Cannot confirm pickup on a Cancelled rental", status_code=409)

    if current_status == "Reserved" and event == "confirmPickup" and not copy_intact:
        raise RentalError("Cannot confirm pickup when comic copy is not intact", status_code=409)

    pair = (current_status, event)
    if pair not in TRANSITIONS:
        raise RentalError(f"Event '{event}' is not allowed from state '{current_status}'", status_code=409)

    return TRANSITIONS[pair]


def count_active_rentals(conn: sqlite3.Connection, reader_id: int) -> int:
    row = conn.execute(
        """
        SELECT COUNT(*) AS cnt
        FROM rentals
        WHERE reader_id = ? AND status IN ('Reserved', 'Active', 'Overdue')
        """,
        (reader_id,),
    ).fetchone()
    return int(row["cnt"])


def find_available_copy(conn: sqlite3.Connection, comic_issue_id: int) -> sqlite3.Row | None:
    return conn.execute(
        """
        SELECT c.*
        FROM comic_copies c
        WHERE c.comic_issue_id = ?
          AND NOT EXISTS (
              SELECT 1
              FROM rentals r
              WHERE r.comic_copy_id = c.id
                AND r.status IN ('Reserved', 'Active', 'Overdue')
          )
        ORDER BY c.id ASC
        LIMIT 1
        """,
        (comic_issue_id,),
    ).fetchone()


def request_rental(conn: sqlite3.Connection, reader_id: int, comic_issue_id: int, now: datetime | None = None) -> dict:
    timestamp = (now or datetime.now(timezone.utc)).isoformat()

    with conn:
        reader = conn.execute("SELECT * FROM readers WHERE id = ?", (reader_id,)).fetchone()
        issue = conn.execute("SELECT * FROM comic_issues WHERE id = ?", (comic_issue_id,)).fetchone()
        if reader is None or issue is None:
            raise RentalError("Reader or comic issue not found", status_code=404)

        if count_active_rentals(conn, reader_id) >= 2:
            raise RentalError("Active rental limit reached (max 2 active rentals)", status_code=409)

        copy = find_available_copy(conn, comic_issue_id)
        if copy is None:
            raise RentalError("Comic issue is out of stock (no available copies)", status_code=409)

        cursor = conn.execute(
            """
            INSERT INTO rentals (reader_id, comic_copy_id, clerk_id, reserved_at, due_at, returned_at, status)
            VALUES (?, ?, NULL, ?, NULL, NULL, 'Reserved')
            """,
            (reader_id, copy["id"], timestamp),
        )
        rental_id = cursor.lastrowid

        conn.execute(
            """
            INSERT INTO notification_outbox (recipient, message, created_at, sent_at)
            VALUES (?, ?, ?, NULL)
            """,
            (reader["email"], f"Rental #{rental_id} reserved for '{issue['title']}'", timestamp),
        )

        created = conn.execute("SELECT * FROM rentals WHERE id = ?", (rental_id,)).fetchone()
        return {
            "id": created["id"],
            "readerId": created["reader_id"],
            "comicCopyId": created["comic_copy_id"],
            "reservedAt": created["reserved_at"],
            "status": created["status"],
        }