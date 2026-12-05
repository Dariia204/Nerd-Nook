# Lab 5 — Build & Tests

## Build Overview

This section documents how the `NerdNook` comic rental system is built and verified against the models created in Labs 1–4.

* **System under test:** `NerdNook` (comic book rental management for `Reader` and `Clerk` roles).
* **Core workflow covered:** `Request Rental` (checking active rental limits and available comic copies, creating a `Reserved` rental, and queueing notifications).
* **Lifecycle & rules covered:** `Rental` states (`Reserved`, `Active`, `Returned`, `Cancelled`, `Overdue`), transitions (`confirmPickup`, `cancel`, `returnCopy`, `after(24 hours)`, `after(rentalDays)`), and the rule of at most two active rentals per reader.

## Build Steps

1. **Prepare project & dependencies:** Ensure the codebase and test runner are set up cleanly in the workspace (without sync conflicts in project folders).
2. **Build / syntax & type check:** Run the project build or check script to verify that source modules compile or parse with no errors.
3. **Run automated tests:** Execute the unit and domain/rule tests covering rental creation, active rental limits, copy availability, and state transitions.

## Test Cases Mapped to Models

| Test Area | Source Model (Labs 1–3) | Expected Behavior |
| --- | --- | --- |
| **Max 2 active rentals** | Use Case `Request Rental` (ext. 4a), Class/ERD rule | Rejects (`409 Conflict` / business error) when a reader already has 2 rentals in `Reserved`, `Active`, or `Overdue`. |
| **No available copies** | Use Case `Request Rental` (ext. 4b), Sequence diagram | Rejects (`409 Conflict` / out of stock) when no intact/available `ComicCopy` remains for the requested `ComicIssue`. |
| **Successful reservation & outbox** | Use Case `Request Rental` (steps 5–7, ext. 6a), Sequence & C4 | Creates a `Rental` in `Reserved` status and records a notification entry even if `Notification Service` is slow or delayed. |
| **Pickup & return transitions** | `Rental` State Machine & State-Event Table | Moves `Reserved → Active` on `confirmPickup` (when copy is intact), `Active → Returned` on `returnCopy`, and `Overdue → Returned` on late return (F2). |
| **Cancellation & expiry** | `Rental` State Machine & State-Event Table (F1, F3) | Moves `Reserved → Cancelled` on `cancel` or `after(24 hours)`; ignores duplicate `cancel` in `Cancelled`; rejects `confirmPickup` on `Cancelled`. |

## What Was Checked in Lab 5

* Verified that the build/check commands and test suite run cleanly and report passing results.
* Confirmed alignment between domain rules (`RentalStatus`, active rental cap, outbox notification) and the documented build/test plan.
