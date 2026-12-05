# Lab 4 — Architecture

## System Context (`context.svg`)

![System Context Diagram](./context.svg)

* **Reader** — browses available comic issues, requests rentals, and cancels reservations.
* **Clerk** — confirms comic pickups and records returned copies.
* **NerdNook** — manages comic copies, rental lifecycles (`Reserved`, `Active`, `Returned`, `Cancelled`, `Overdue`), and active rental rules.
* **Notification Service** — external service that delivers reservation confirmations, pickup notices, and overdue reminders.

## Container Diagram (`containers.svg`)

![Container Diagram](./containers.svg)

| Container | Responsibility | Does NOT Do |
| --- | --- | --- |
| **Web App** | Displays comic issues, rental forms, and rental statuses; performs basic input checks. | Does not enforce business rules or access the database directly. |
| **API** | Handles rental requests, pickups, returns, and cancellations; checks active rental limits and copy availability; manages state transitions and queues notifications. | Does not render UI pages or send notifications directly without the external service. |
| **Database** | Stores readers, clerks, comic issues, comic copies, rentals, and queued notifications; enforces keys and data integrity. | Does not call external services or implement UI logic. |

## Key Architectural Decisions

* **Transactional Outbox for Notifications:** Saving a rental and queueing a notification happen together in the database, while sending to `Notification Service` happens asynchronously so a slow or temporary notification outage does not block or lose a rental request.
* **Single API + Relational Database:** Keeps consistency simple when checking available copies and active rental limits (`max 2` active rentals per reader) without splitting into unnecessary services.
