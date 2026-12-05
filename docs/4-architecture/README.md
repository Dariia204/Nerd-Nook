# Lab 4 — Architecture

## C4 Level 1: System Context Diagram

```mermaid
C4Context
    title System Context diagram for NerdNook

    Person(reader, "Reader", "Browses available comic issues, requests rentals, and cancels reservations.")
    Person(clerk, "Clerk", "Confirms comic pickups and records returned copies.")

    System(nerdnook, "NerdNook", "Tracks comic book inventory, rental lifecycles, and active rental limits.")

    System_Ext(notif, "Notification Service", "Delivers reservation confirmations, pickup notices, and overdue reminders.")

    Rel(reader, nerdnook, "Browses issues and manages rentals using")
    Rel(clerk, nerdnook, "Confirms pickups and returns using")
    Rel(nerdnook, notif, "Sends rental notifications via")
```

## C4 Level 2: Container Diagram

```mermaid
C4Container
    title Container diagram for NerdNook

    Person(reader, "Reader", "Comic shop member")
    Person(clerk, "Clerk", "Comic shop staff")

    System_Boundary(c1, "NerdNook") {
        Container(web, "Web App", "HTML, CSS, JavaScript", "Provides screens for browsing issues, requesting rentals, and clerk check-in/out.")
        Container(api, "API Application", "Python / Node.js REST API", "Enforces business rules (max 2 active rentals, copy availability, state transitions).")
        ContainerDb(db, "Database", "Relational SQL (SQLite / PostgreSQL)", "Stores readers, clerks, comic issues, copies, rentals, and notification outbox.")
    }

    System_Ext(notif, "Notification Service", "External messaging / email provider")

    Rel(reader, web, "Uses", "HTTPS")
    Rel(clerk, web, "Uses", "HTTPS")
    Rel(web, api, "Makes API calls to", "JSON / HTTPS")
    Rel(api, db, "Reads from and writes to", "SQL")
    Rel(api, notif, "Sends queued notifications to", "HTTPS / Async")
```

## Container Responsibilities

| Container | Technology | Responsibility | Does NOT Do |
|---|---|---|---|
| Web App | HTML, CSS, JS | Renders comic catalog, rental forms, and status views; validates basic input fields. | Does not enforce concurrency or active rental limits on its own; does not query the database directly. |
| API Application | REST API (Python / Node.js) | Executes use cases (Request Rental, Confirm Pickup, Return Comic, Cancel Rental), enforces BR-1..BR-3, manages Rental state transitions, and writes to `notification_outbox`. | Does not render HTML pages or deliver emails directly without the external provider. |
| Database | Relational SQL | Persists domain entities (`readers`, `clerks`, `comic_issues`, `comic_copies`, `rentals`) and ensures referential integrity via PK/FK/UK constraints. | Does not execute HTTP calls or send notifications. |

## Key Architectural Decisions

### Decision 1: Transactional Outbox for Notification Service

- **Context:** In Request Rental (Extension 6a), the external Notification Service might be slow or temporarily unavailable.
- **Decision:** The API Application writes the Reserved rental and an entry in `notification_outbox` within the same database transaction, then dispatches notifications asynchronously.
- **Trade-off:** Adds a background/retry step and one extra table, but guarantees that a reservation is never lost or blocked when the external service is down.

### Decision 2: Single REST API + Relational Database (Modular Monolith)

- **Context:** NerdNook serves a local comic shop with strict consistency needs (preventing two readers from reserving the last copy at the same time).
- **Decision:** Use a single stateless REST API backed by a relational SQL database with transactions rather than microservices.
- **Trade-off:** Simpler deployment and strong ACID transactions for copy availability checks, while still keeping clear separation between UI (Web App), business rules (API), and storage (Database).
