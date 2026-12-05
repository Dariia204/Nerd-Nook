# Lab 1: Requirements

![Use Case Diagram](use-case-diagram.svg)

## Actors

| Actor | Kind | What they want from the system |
| --- | --- | --- |
| Reader | primary, a person | find comic issues and rent them for a short period |
| Clerk | primary, a person | hand over reserved comics and record returns |
| Notification Service | supporting, an external system | delivers rental status updates and reminders |

## Use Case Specification: Request Rental

| Field | Content |
| --- | --- |
| Primary actor | Reader |
| Level | user goal |
| Precondition | The reader is signed in. |
| Success guarantee | A rental with the status `Reserved` is stored for this reader and comic issue, available copy count decreases by one, and a notification is queued or sent. |

### Main Success Scenario

1. Reader chooses a comic issue from the list of available issues.
2. System shows the comic issue title, series and universe, rental period, and number of available copies.
3. Reader submits a rental request for the chosen comic issue.
4. System checks that the reader has fewer than two active rentals and that at least one copy is available.
5. System stores the rental with the status `Reserved` and updates available copy count.
6. System sends a rental confirmation notification via the notification service.
7. System shows the reader the rental details and its status.

### Extensions

* **4a.** The reader already has two active rentals (`Reserved`, `Active`, or `Overdue`): System refuses the request and shows the active rental limit. The use case ends.
* **4b.** No copies of the comic issue are available anymore: System informs the reader that the issue is out of stock. The use case continues at step 1.
* **6a.** The notification service cannot be reached now: System keeps the `Reserved` rental and schedules the notification to be sent later. The use case continues at step 7.

### Terms Used Above

* **Available comic issue** — a comic issue that has at least one copy ready to rent.
* **Active rental** — a rental currently in state `Reserved`, `Active`, or `Overdue`.
