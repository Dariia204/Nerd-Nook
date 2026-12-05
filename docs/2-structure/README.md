# Lab 2 — Structure and data

## Class diagram (domain model)

```mermaid
classDiagram
direction LR

class Reader {
  name
  email
  membershipCard
}

class Clerk {
  name
  email
}

class ComicIssue {
  title
  series
  issueNumber
  universe
  rentalDays
  /availableCopies
}

class ComicCopy {
  inventoryCode
  conditionNote
}

class Rental {
  reservedAt
  dueAt
  returnedAt
  status: RentalStatus
}

class RentalStatus {
  <<enumeration>>
  Reserved
  Active
  Returned
  Cancelled
  Overdue
}

Reader "1" --> "0..*" Rental : requests
ComicIssue "1" --> "1..*" ComicCopy : has
ComicCopy "1" --> "0..*" Rental : covers
Clerk "1" --> "0..*" Rental : processes
Rental ..> RentalStatus
```

**How to read it:**

- A `Reader` requests zero or more `Rental` records; each `Rental` is requested by one `Reader`.
- A `ComicIssue` has one or more `ComicCopy` items; each `ComicCopy` belongs to one `ComicIssue`.
- A `ComicCopy` covers zero or more `Rental` records over time; each `Rental` is for one `ComicCopy`.
- A `Clerk` processes zero or more `Rental` records; each `Rental` is processed by one `Clerk` (or none until handled).
- `/availableCopies` is a derived value (computed from available copies, not stored as a column).

**A rule that the diagram cannot show:** a reader can have at most two active rentals at the same time (`Reserved`, `Active`, or `Overdue`).

## ERD

```mermaid
erDiagram
    readers ||--o{ rentals : requests
    comic_issues ||--|{ comic_copies : has
    comic_copies ||--o{ rentals : covers
    clerks ||--o{ rentals : processes

    readers {
        integer id PK
        text name
        text email UK
        text membership_card UK
    }

    clerks {
        integer id PK
        text name
        text email UK
    }

    comic_issues {
        integer id PK
        text title
        text series
        integer issue_number
        text universe
        integer rental_days
    }

    comic_copies {
        integer id PK
        integer comic_issue_id FK
        text inventory_code UK
        text condition_note
    }

    rentals {
        integer id PK
        integer reader_id FK
        integer comic_copy_id FK
        integer clerk_id FK
        text reserved_at
        text due_at
        text returned_at
        text status
    }

    notification_outbox {
        integer id PK
        text recipient
        text message
        text created_at
        text sent_at
    }
```

## From the class diagram to the ERD

| In the class diagram | In the ERD | Rule used |
|---|---|---|
| `class Reader` | table `readers` with `id` PK | a class becomes a table; its name is plural and lower-case |
| `ComicIssue "1" --> "1..*" ComicCopy` | `comic_copies.comic_issue_id` FK | one-to-many: the foreign key is on the "many" side |
| `Reader "1" --> "0..*" Rental` | `rentals.reader_id` FK | one-to-many: the foreign key is on the "many" side |
| `ComicCopy "1" --> "0..*" Rental` | `rentals.comic_copy_id` FK | one-to-many: the foreign key is on the "many" side |
| `Clerk "1" --> "0..*" Rental` | `rentals.clerk_id` FK | one-to-many: the foreign key is on the "many" side |
| `Rental.status: RentalStatus` | `rentals.status` | enumeration becomes a column with allowed state values |
| `/availableCopies` | no column in ERD | derived attribute is computed rather than stored |

**A rule the ERD cannot express — and where it will be enforced:**

- At most two active rentals per reader (`Reserved`, `Active`, or `Overdue`): enforced in the application's business logic when creating or updating a rental (and can also be guarded by database logic).
