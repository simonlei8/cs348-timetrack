import sqlite3
import tempfile
import os
from database import get_db

with tempfile.TemporaryDirectory() as folder:
    path = os.path.join(folder, "test.db")

    source = get_db()
    a = sqlite3.connect(path)
    source.backup(a)
    source.close()

    b = sqlite3.connect(path)

    try:
        activity_id, original = a.execute(
            "SELECT activity_id, status FROM Activities LIMIT 1"
        ).fetchone()

        updated = "Scheduled" if original == "Completed" else "Completed"
        query = "SELECT status FROM Activities WHERE activity_id = ?"

        print("Original:", original)

        a.execute("BEGIN IMMEDIATE")
        a.execute(
            "UPDATE Activities SET status = ? WHERE activity_id = ?",
            (updated, activity_id)
        )

        print("A before commit:", a.execute(query, (activity_id,)).fetchone()[0])
        print("B before commit:", b.execute(query, (activity_id,)).fetchone()[0])

        a.rollback()
        print("B after rollback:", b.execute(query, (activity_id,)).fetchone()[0])

        a.execute("BEGIN IMMEDIATE")
        a.execute(
            "UPDATE Activities SET status = ? WHERE activity_id = ?",
            (updated, activity_id)
        )
        a.commit()

        print("B after commit:", b.execute(query, (activity_id,)).fetchone()[0])

    finally:
        a.close()
        b.close()