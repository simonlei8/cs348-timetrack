
import sqlite3

DB_NAME = "timetrack.db"


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()

    conn.executescript("""
        CREATE TABLE IF NOT EXISTS Categories (
            category_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS Projects (
            project_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS Activities (
            activity_id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT,
            activity_date TEXT NOT NULL,
            start_time TEXT NOT NULL,
            planned_minutes INTEGER NOT NULL
                CHECK (planned_minutes > 0),
            actual_minutes INTEGER
                CHECK (actual_minutes >= 0),
            status TEXT NOT NULL
                CHECK (status IN ('Scheduled', 'Completed', 'Cancelled')),
            category_id INTEGER NOT NULL,
            project_id INTEGER,
            FOREIGN KEY (category_id)
                REFERENCES Categories(category_id),
            FOREIGN KEY (project_id)
                REFERENCES Projects(project_id)
        );
        
        CREATE INDEX IF NOT EXISTS idx_activities_date
        ON Activities(activity_date, start_time);

        CREATE INDEX IF NOT EXISTS idx_activities_category_date
        ON Activities(category_id, activity_date);

        CREATE INDEX IF NOT EXISTS idx_activities_project_date
        ON Activities(project_id, activity_date);
    """)

    conn.executemany(
        "INSERT OR IGNORE INTO Categories (name) VALUES (?)",
        [
            ("Coursework",),
            ("Research",),
            ("Personal",),
            ("Volunteering",)
        ]
    )

    conn.executemany(
        "INSERT OR IGNORE INTO Projects (name) VALUES (?)",
        [
            ("CS348",),
            ("PHYS241",),
            ("XRF Research",),
            ("PhD Applications",)
        ]
    )

    conn.commit()
    conn.close()

    print("TimeTrack database initialized successfully")


if __name__ == "__main__":
    init_db()
