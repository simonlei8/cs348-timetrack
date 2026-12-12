# AI Usage:
# I used Gemini during Stage 1 to help set up Flask.
# During Stage 2, I used ChatGPT to help design the database,
# develop Flask routes and SQL queries, and create the interface.
# I tested the application and reviewed the code against official
# Python, Flask, and SQLite documentation.
# Stage 3: I used ChatGPT to help add and test database indexes,
# review SQL injection protection, and test SQLite transactions
# and isolation using a temporary database copy.
# I reviewed the code and verified the Stage 3 test results myself.

from flask import Flask, render_template, request, redirect, url_for
from database import get_db, init_db

app = Flask(__name__)


@app.route("/")
def index():
    conn = get_db()

    # Retrieve activities and their category/project names
    activities = conn.execute("""
        SELECT
            a.activity_id,
            a.title,
            a.description,
            a.activity_date,
            a.start_time,
            a.planned_minutes,
            a.actual_minutes,
            a.status,
            c.name AS category_name,
            p.name AS project_name
        FROM Activities a
        JOIN Categories c
            ON a.category_id = c.category_id
        LEFT JOIN Projects p
            ON a.project_id = p.project_id
        ORDER BY a.activity_date, a.start_time
    """).fetchall()

    # Retrieve options for dynamic dropdowns
    categories = conn.execute("""
        SELECT category_id, name
        FROM Categories
        ORDER BY name
    """).fetchall()

    projects = conn.execute("""
        SELECT project_id, name
        FROM Projects
        ORDER BY name
    """).fetchall()

    conn.close()

    return render_template(
        "index.html",
        activities=activities,
        categories=categories,
        projects=projects
    )


# ----------------------------------------
# ADD ACTIVITY
# ----------------------------------------

@app.route("/add", methods=["GET", "POST"])
def add_activity():
    conn = get_db()

    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        activity_date = request.form["activity_date"]
        start_time = request.form["start_time"]
        planned_minutes = int(request.form["planned_minutes"])
        actual_minutes = request.form["actual_minutes"]
        status = request.form["status"]
        category_id = int(request.form["category_id"])
        project_id = request.form["project_id"]

        # Convert empty optional fields to NULL
        actual_minutes = int(actual_minutes) if actual_minutes else None
        project_id = int(project_id) if project_id else None

        conn.execute("""
            INSERT INTO Activities (
                title, description, activity_date,
                start_time, planned_minutes, actual_minutes,
                status, category_id, project_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            title, description, activity_date,
            start_time, planned_minutes, actual_minutes,
            status, category_id, project_id
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("index"))

    categories = conn.execute(
        "SELECT * FROM Categories ORDER BY name"
    ).fetchall()

    projects = conn.execute(
        "SELECT * FROM Projects ORDER BY name"
    ).fetchall()

    conn.close()

    return render_template(
        "activity_form.html",
        activity=None,
        categories=categories,
        projects=projects
    )


# ----------------------------------------
# EDIT ACTIVITY
# ----------------------------------------

@app.route("/edit/<int:activity_id>", methods=["GET", "POST"])
def edit_activity(activity_id):
    conn = get_db()

    activity = conn.execute("""
        SELECT * FROM Activities
        WHERE activity_id = ?
    """, (activity_id,)).fetchone()

    if activity is None:
        conn.close()
        return "Activity not found", 404

    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        activity_date = request.form["activity_date"]
        start_time = request.form["start_time"]
        planned_minutes = int(request.form["planned_minutes"])
        actual_minutes = request.form["actual_minutes"]
        status = request.form["status"]
        category_id = int(request.form["category_id"])
        project_id = request.form["project_id"]

        actual_minutes = int(actual_minutes) if actual_minutes else None
        project_id = int(project_id) if project_id else None

        conn.execute("""
            UPDATE Activities
            SET title = ?,
                description = ?,
                activity_date = ?,
                start_time = ?,
                planned_minutes = ?,
                actual_minutes = ?,
                status = ?,
                category_id = ?,
                project_id = ?
            WHERE activity_id = ?
        """, (
            title, description, activity_date,
            start_time, planned_minutes, actual_minutes,
            status, category_id, project_id, activity_id
        ))

        conn.commit()
        conn.close()

        return redirect(url_for("index"))

    categories = conn.execute(
        "SELECT * FROM Categories ORDER BY name"
    ).fetchall()

    projects = conn.execute(
        "SELECT * FROM Projects ORDER BY name"
    ).fetchall()

    conn.close()

    return render_template(
        "activity_form.html",
        activity=activity,
        categories=categories,
        projects=projects
    )


# ----------------------------------------
# DELETE ACTIVITY
# ----------------------------------------

@app.route("/delete/<int:activity_id>", methods=["POST"])
def delete_activity(activity_id):
    conn = get_db()

    conn.execute("""
        DELETE FROM Activities
        WHERE activity_id = ?
    """, (activity_id,))

    conn.commit()
    conn.close()

    return redirect(url_for("index"))


# ----------------------------------------
# TIME ANALYTICS REPORT
# ----------------------------------------

@app.route("/report")
def report():
    conn = get_db()

    # Retrieve filter values from the URL
    start_date = request.args.get("start_date", "")
    end_date = request.args.get("end_date", "")
    category_id = request.args.get("category_id", "")
    project_id = request.args.get("project_id", "")
    status = request.args.get("status", "")

    # Build the WHERE clause based on user selections
    conditions = []
    params = []

    if start_date:
        conditions.append("a.activity_date >= ?")
        params.append(start_date)

    if end_date:
        conditions.append("a.activity_date <= ?")
        params.append(end_date)

    if category_id:
        conditions.append("a.category_id = ?")
        params.append(category_id)

    if project_id:
        conditions.append("a.project_id = ?")
        params.append(project_id)

    if status:
        conditions.append("a.status = ?")
        params.append(status)

    where_sql = ""

    if conditions:
        where_sql = "WHERE " + " AND ".join(conditions)

    # Query 1: Retrieve matching activities
    activities = conn.execute(f"""
        SELECT
            a.activity_id,
            a.title,
            a.activity_date,
            a.start_time,
            a.planned_minutes,
            a.actual_minutes,
            a.status,
            c.name AS category_name,
            p.name AS project_name
        FROM Activities a
        JOIN Categories c
            ON a.category_id = c.category_id
        LEFT JOIN Projects p
            ON a.project_id = p.project_id
        {where_sql}
        ORDER BY a.activity_date, a.start_time
    """, params).fetchall()

    # Query 2: Calculate statistics for the same filtered data
    stats = conn.execute(f"""
        SELECT
            COUNT(*) AS total_activities,

            COUNT(CASE
                WHEN a.status = 'Completed' THEN 1
            END) AS completed_activities,

            COALESCE(SUM(a.planned_minutes), 0)
                AS total_planned,

            COALESCE(SUM(a.actual_minutes), 0)
                AS total_actual,

            ROUND(AVG(a.actual_minutes), 1)
                AS average_actual,

            COALESCE(
                ROUND(
                    100.0 * COUNT(CASE
                        WHEN a.status = 'Completed' THEN 1
                    END) / NULLIF(COUNT(*), 0),
                    1
                ),
                0
            ) AS completion_rate

        FROM Activities a
        {where_sql}
    """, params).fetchone()

    # Retrieve options for dynamic dropdowns
    categories = conn.execute("""
        SELECT category_id, name
        FROM Categories
        ORDER BY name
    """).fetchall()

    projects = conn.execute("""
        SELECT project_id, name
        FROM Projects
        ORDER BY name
    """).fetchall()

    conn.close()

    return render_template(
        "report.html",
        activities=activities,
        stats=stats,
        categories=categories,
        projects=projects,
        start_date=start_date,
        end_date=end_date,
        selected_category=category_id,
        selected_project=project_id,
        selected_status=status
    )

if __name__ == "__main__":
    init_db()
    app.run(debug=True)