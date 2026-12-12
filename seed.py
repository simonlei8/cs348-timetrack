
from database import get_db, init_db

init_db()

conn = get_db()

# Sample activities
activities = [
    (
        "CS348 Project",
        "Develop Stage 2 database application",
        "2026-11-10", "18:00",
        120, 150, "Completed", 1, 1
    ),
    (
        "Physics Homework",
        "Complete physics homework problems",
        "2026-11-10", "14:00",
        60, 75, "Completed", 1, 2
    ),
    (
        "XRF Data Analysis",
        "Analyze elemental patterns in tissue scans",
        "2026-11-11", "10:00",
        90, None, "Scheduled", 2, 3
    ),
    (
        "CS348 Exam Review",
        "Review SQL queries and indexing",
        "2026-11-11", "15:00",
        120, None, "Scheduled", 1, 1
    ),
    (
        "Gym",
        "Workout session",
        "2026-11-11", "17:00",
        45, None, "Scheduled", 3, None
    ),
    (
        "PhD Application Research",
        "Research graduate programs and funding",
        "2026-11-09", "11:00",
        90, 120, "Completed", 2, 4
    ),
    (
        "Meeting",
        "Prepare and attend meeting",
        "2026-11-13", "18:00",
        120, None, "Scheduled", 4, None
    ),
    (
        "Physics Exam Review",
        "Review electromagnetism concepts",
        "2026-11-12", "13:00",
        90, None, "Scheduled", 1, 2
    ),
    (
        "Research Meeting",
        "Discuss research progress",
        "2026-11-09", "10:00",
        60, 60, "Completed", 2, 3
    ),
    (
        "Personal Reading",
        "Read for leisure",
        "2026-11-09", "21:00",
        30, 25, "Completed", 3, None
    )
]

# Only add sample data if Activities is empty
count = conn.execute(
    "SELECT COUNT(*) FROM Activities"
).fetchone()[0]

if count == 0:
    conn.executemany("""
        INSERT INTO Activities (
            title,
            description,
            activity_date,
            start_time,
            planned_minutes,
            actual_minutes,
            status,
            category_id,
            project_id
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, activities)

    conn.commit()
    print("10 sample activities added successfully")
else:
    print("Activities already exist. No duplicates added.")

conn.close()
