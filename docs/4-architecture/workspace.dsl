workspace "NerdNook" "Comic book rental management system for tracking copies, rentals, and reader limits." {

    model {
        reader = person "Reader" "Browses available comic issues, requests rentals, and cancels reservations."
        clerk = person "Clerk" "Confirms comic pickups and records returned copies."

        nerdnook = softwareSystem "NerdNook" "Tracks comic copies, rental lifecycles, and active rental limits." {
            webApp = container "Web App" "Displays comic catalog, rental actions, and rental status" "HTML, CSS, JavaScript" "Browser"
            api = container "API" "Enforces business rules, rental limits, and state transitions" "REST API"
            database = container "Database" "Stores readers, clerks, comic issues, copies, rentals, and outbox" "SQLite / PostgreSQL" "Database"
        }

        notificationService = softwareSystem "Notification Service" "Sends reservation, pickup, return, and overdue notifications" "External"

        reader -> webApp "Browses issues and manages rentals using"
        clerk -> webApp "Confirms pickups and returns using"
        webApp -> api "Calls" "JSON / HTTPS"
        api -> database "Reads and writes" "SQL"
        api -> notificationService "Sends notifications via" "HTTPS / Async"
    }

    views {
        systemContext nerdnook "context" {
            include *
            autolayout tb
        }
        container nerdnook "containers" {
            include *
            autolayout tb
        }
        styles {
            element "Person" {
                shape Person
                background #08427b
                color #ffffff
            }
            element "Software System" {
                background #1168bd
                color #ffffff
            }
            element "External" {
                background #8a8a8a
                color #ffffff
            }
            element "Container" {
                background #438dd5
                color #ffffff
            }
            element "Database" {
                shape Cylinder
            }
            element "Browser" {
                shape WebBrowser
            }
        }
    }
}
