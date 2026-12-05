Kyshenia Dariia, Software Engineering, group-32

# NerdNook

NerdNook is a rental system for a local superhero comic book shop covering universes such as Marvel, DC, Star Wars, and Transformers. Readers browse available comic issues, request rentals, and return copies on time, while clerks manage inventory, confirm pickups, and process returns. Today this is tracked manually in a notebook and chats, so readers lose track of due dates and two people can ask for the last copy of an issue at once.

## Facts

| Aspect | Value |
| --- | --- |
| Human roles | Reader, Clerk |
| Main use case | Request Rental |
| Entity with a life cycle | Rental (`Reserved`, `Active`, `Returned`, `Cancelled`, `Overdue`) |
| External system | Notification Service |

## Business Rules

| ID | Rule |
| --- | --- |
| BR-1 | A reader can have at most two active rentals at the same time (an active rental is one in state `Reserved`, `Active`, or `Overdue`). |
| BR-2 | A comic issue can be reserved only while it has at least one available copy. |
| BR-3 | A rental that is not picked up within 24 hours of reservation is cancelled and its copy becomes available again. |
