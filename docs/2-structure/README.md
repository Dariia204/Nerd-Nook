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
