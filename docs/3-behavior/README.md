# Lab 3 — Behavior

## Sequence Diagram: Request Rental

```mermaid
sequenceDiagram
actor Reader
participant Web as Web App
participant API
participant DB as Database
participant Notif as Notification Service

Note over Reader, Web: the list of available comic issues is on the screen (steps 1-2)
Reader->>Web: requestRental(comicIssue)
Web->>API: POST /rentals
API->>DB: read reader's active rentals and available copies for comic issue
DB-->>API: rows

alt reader already has 2 active rentals (4a)
    API-->>Web: 409 Conflict, active rental limit reached
    Web-->>Reader: shows active rental limit message
else no copies available (4b)
    API-->>Web: 409 Conflict, issue out of stock
    Web-->>Reader: shows out of stock message
else rental is allowed
    API->>DB: insert rental (Reserved) and queue notification in outbox
    DB-->>API: saved
    API-->>Web: 201 Created, with rental details
    Web-->>Reader: shows rental details and Reserved status
    Note over API, Notif: asynchronously, without blocking response (6a)
    API-)Notif: send "Rental reserved" notification
end
```

## How the Diagram Follows the Use Case (Request Rental)

| Use Case (Request Rental) | In the Sequence Diagram |
|---|---|
| Steps 1–2: reader selects a comic issue and views details | Covered before the request (see top note); loaded via `GET /comic-issues`. |
| Steps 3–4: reader submits request, system checks active rentals and copies | `requestRental`, `POST /rentals`, and reading rows from Database. |
| Extension 4a: reader already has two active rentals | First `alt` branch: `409 Conflict`, active rental limit reached. |
| Extension 4b: no available copies remain | Second `alt` branch: `409 Conflict`, issue out of stock. |
| Steps 5 and 7: store Reserved rental and show details | Third `alt` branch: insert rental (Reserved) and `201 Created`. |
| Step 6 and Extension 6a: send notification even if service is delayed | Asynchronous message `API-) Notif` after saving to `notification_outbox`. |

## State Machine: Rental

```mermaid
stateDiagram-v2
direction LR

[*] --> Reserved : reserve / notify reader
Reserved --> Active : confirmPickup [copy is intact] / notify reader
Reserved --> Cancelled : cancel / notify reader
Reserved --> Cancelled : after(24 hours) / notify reader
Active --> Returned : returnCopy / notify reader
Active --> Overdue : after(rentalDays) / notify reader
Overdue --> Returned : returnCopy / notify reader

Returned --> [*]
Cancelled --> [*]
```

## State-Event Table

| State \ Event | confirmPickup | cancel | returnCopy | after(24 hours) | after(rentalDays) |
|---|---|---|---|---|---|
| Reserved | → Active [copy is intact]; else reject | → Cancelled (F1) | reject | → Cancelled | n/a |
| Active | reject | reject | → Returned | n/a | → Overdue |
| Overdue | reject | reject | → Returned (F2) | n/a | n/a |
| Returned | reject | reject | reject | n/a | n/a |
| Cancelled | reject (F3) | ignore | reject | n/a | n/a |

**Note:** the `after(24 hours)` timer applies only while in Reserved; the `after(rentalDays)` timer applies only while in Active.

## Findings

| # | Cell | What the table showed | Decision |
|---|---|---|---|
| F1 | Reserved × cancel | Both the reader and the 24-hour timeout can cancel a Reserved rental, and a reader might click cancel right as the timer fires. | Allowed cancel in Reserved (→ Cancelled), while a repeated cancel in Cancelled is treated as ignore so double clicks do not produce an error. |
| F2 | Overdue × returnCopy | An overdue rental must still allow returning the comic copy so the copy becomes available again and the rental closes properly. | Kept transition Overdue → Returned on returnCopy with notification to the reader. |
| F3 | Cancelled × confirmPickup | A reader may arrive at the shop right after the 24-hour reservation window expired and the rental became Cancelled. | Reject pickup on a Cancelled rental; the clerk must create a new reservation if a copy is still free. |
