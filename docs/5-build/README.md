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

* **Requirements:** Python 3.10+ (uses built-in `sqlite3`, `http.server`, and `unittest`; no external packages required). Commands below are written for Windows (Git Bash / Command Prompt; use `python` or `py`).

Start the API server (creates `nerdnook.db` on first run):

```text
python -m src.api