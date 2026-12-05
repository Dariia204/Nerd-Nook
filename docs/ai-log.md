# AI log

One short entry per lab — a few honest lines are enough.
If you did not use AI in a lab, write one line instead: "Lab 2 — AI not used."
Never give an AI tool passwords, keys or other people's personal data.

## Lab 1 — 2026-12-05

| | |
| --- | --- |
| **Tool** | Gemini |
| **What I asked** | Step-by-step guidance for Lab 1 on the comic book rental system NerdNook: main README.md description and business rules, PlantUML use case diagram, use case specification for Request Rental, and fixing SVG preview in docs/1-requirements. |
| **What I accepted** | Accepted the structure of the main README.md, business rules, use case list, and Request Rental specification; checked the diagram in PlantUML and verified that use-case-diagram.svg renders on GitHub in an incognito window. |
| **What I rejected, and why** | Rejected the first film-rental naming ideas in favor of a superhero comic rental system (NerdNook) and double-checked the uploaded SVG after seeing the starter image cached in the preview. |

## Lab 2 — 2026-12-05

| | |
| --- | --- |
| **Tool** | Gemini |
| **What I asked** | Help structuring the Mermaid domain class diagram, ERD, mapping table, and business rule outside database keys for NerdNook in docs/2-structure/README.md. |
| **What I accepted** | Accepted the 5 domain classes (Reader, Clerk, ComicIssue, ComicCopy, Rental), RentalStatus enumeration, ERD tables with foreign keys, and mapping table; checked that both Mermaid diagrams render cleanly on GitHub. |
| **What I rejected, and why** | Checked and kept only the attributes needed for our rental scope without adding extra unnecessary tables or software-layer classes. |

## Lab 3 — 2026-12-05

| | |
| --- | --- |
| **Tool** | Gemini |
| **What I asked** | Help build the Mermaid sequence diagram for Request Rental, the state machine for Rental, the full state-event table, and findings for NerdNook in docs/3-behavior/README.md. |
| **What I accepted** | Accepted the sequence diagram with branches for extensions 4a, 4b, and async notification 6a, the 5-state Rental state machine, the complete state-event matrix, and the three findings; verified that both diagrams render properly on GitHub. |
| **What I rejected, and why** | Kept the interaction flow aligned strictly with the exact steps and statuses defined in Labs 1 and 2 without adding extra unrequested states or actors. |

## Lab 4 — 2026-12-05

| | |
| --- | --- |
| **Tool** | Gemini |
| **What I asked** | Help structure C4 System Context and Container diagrams in Mermaid, container responsibilities, and key architectural decisions for NerdNook in docs/4-architecture/README.md. |
| **What I accepted** | Accepted the C4 Level 1 and Level 2 Mermaid diagrams, the container responsibility table, and the architectural decisions on the transactional outbox and modular monolith; verified that both C4 diagrams render cleanly on GitHub. |
| **What I rejected, and why** | Rejected splitting the backend into microservices because a single REST API with SQL transactions is simpler and safer for preventing double-booking of the last comic copy. |

## Lab 5 — 2026-12-05

| | |
| --- | --- |
| **Tool** | Gemini |
| **What I asked** | Help create the vertical slice of Request Rental in Python (SQLite schema, rental business rules and state transition table, API handler, and unit tests) plus docs/5-build/README.md comparing the code against the models. |
| **What I accepted** | Accepted the SQLite schema matching the Lab 2 ERD, the single TRANSITIONS mapping and request_rental() logic, the unit tests in tests/test_rentals.py, and the comparison table with MVP absences. |
| **What I rejected, and why** | Kept the implementation focused on the single main use case Request Rental and core state transitions instead of building extra use cases or external dependencies. |
