# Lab 5 — Build & Check

## What Was Built

Built a vertical slice of the main use case **Request Rental** for **NerdNook** (`POST /rentals` and `GET /rentals` backed by SQLite), along with the `Rental` state transition table and automated tests.

| File | What It Is | Model It Follows |
| --- | --- | --- |
| `src/db.py` | SQLite schema (`readers`, `clerks`, `comic_issues`, `comic_copies`, `rentals`, `notification_outbox`) and seed data | Lab 2 ERD & mapping table |
| `src/rentals.py` | `request_rental()` operation, active rental count / copy availability checks, and `TRANSITIONS` / `next_state()` | Lab 1 `Request Rental` spec, Lab 2 rule, Lab 3 state machine |
| `src/api.py` | Lightweight HTTP endpoint handling `POST /rentals` and `GET /rentals` | Lab 3 sequence diagram & Lab 4 `API` container |
| `tests/test_rentals.py` | Automated unit tests for state transitions, F1–F3 findings, active rental cap (max 2), and out-of-stock handling | Lab 3 state-event table & findings |

## How to Run It
- Use the following test execution command.
```text
python -m unittest discover -s tests -v
```
- **Requirements:** Python 3.10+ (uses built-in `sqlite3`, `http.server`, and `unittest`; no external packages required). Commands below are written for Windows (Git Bash / Command Prompt; use `python` or `py`).

Start the API server (creates `nerdnook.db` on first run):

```text
python -m src.api
```

Create a rental request:

```text
curl -X POST http://127.0.0.1:8000/rentals -H "Content-Type: application/json" -d "{\"readerId\": 1, \"comicIssueId\": 1}"
```

Example response (201):

```json
{"id": 1, "readerId": 1, "comicCopyId": 1, "reservedAt": "...", "status": "Reserved"}
```

After two active rentals for reader 1, a third request is refused (409 Conflict):

```json
{"error": "Active rental limit reached (max 2 active rentals)"}
```

## The State Machine in the Code

Transitions for `Rental` live in one place — `TRANSITIONS` and `next_state()` in `src/rentals.py`:

```python
TRANSITIONS = {
    ("Reserved", "confirmPickup"): "Active",      # guard: [copy is intact]
    ("Reserved", "cancel"): "Cancelled",          # finding F1
    ("Reserved", "after(24 hours)"): "Cancelled",
    ("Active", "returnCopy"): "Returned",
    ("Active", "after(rentalDays)"): "Overdue",
    ("Overdue", "returnCopy"): "Returned",        # finding F2
}
```

## Code Against the Models

| # | In the Models | In the Code | Verdict | Decision |
| --- | --- | --- | --- | --- |
| 1 | Use case Request Rental: checks active rental cap (max 2) and available copy, stores Reserved rental and outbox entry | `request_rental()` in `src/rentals.py` checks both limits and inserts into `rentals` + `notification_outbox` in one transaction | convergence | — |
| 2 | Class diagram & ERD: Rental statuses Reserved, Active, Returned, Cancelled, Overdue | `CHECK (status IN ('Reserved', 'Active', 'Returned', 'Cancelled', 'Overdue'))` in `src/db.py` and `TRANSITIONS` in `src/rentals.py` | convergence | — |
| 3 | Sequence diagram: `POST /rentals` returns 409 Conflict on limit/stock issues and 201 Created on success | `src/api.py` maps `RentalError(409)` to 409 JSON error and successful `request_rental()` to 201 | convergence | — |
| 4 | C4 model: Web App container for browser UI | Not built yet; the vertical slice is driven via HTTP requests and automated tests | absence | Accept for MVP: focus first on API + DB slice and business rules; UI can follow later. |
| 5 | C4 & sequence diagram: Notification Service delivers notifications asynchronously | Rows are inserted into `notification_outbox`, but no background worker calls an external notification service yet | absence | Accept for MVP: simulating delivery via `notification_outbox` keeps the slice self-contained and testable offline. |
| 6 | Use case precondition: reader is signed in | `readerId` is passed directly in the request body without authentication | absence | Accept for MVP only; authentication must be added before real multi-user operation. |

**What the comparison showed:** The core vertical slice of Request Rental, the five Rental statuses, and the 409/201 responses match the models from Labs 1–3. Three planned parts (Web App UI, live Notification Service dispatch, and reader sign-in) are intentionally deferred as MVP absences with documented trade-offs.
