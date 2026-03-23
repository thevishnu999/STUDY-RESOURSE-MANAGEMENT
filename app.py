from __future__ import annotations

import sqlite3
from pathlib import Path

from flask import Flask, flash, g, redirect, render_template, request, url_for

# Flask application setup
app = Flask(__name__)
app.config["DATABASE"] = Path(__file__).parent / "database.db"
app.config["SECRET_KEY"] = "change-me-for-production"  # Demo-only secret

# Predefined subjects shown in the UI
SUBJECT_CHOICES = [
    "Programming",
    "Mathematics",
    "Physics",
    "Web Development",
    "Data Science",
    "Electronics",
]


def get_db() -> sqlite3.Connection:
    """Return a SQLite connection stored on the Flask application context."""
    if "db" not in g:
        connection = sqlite3.connect(app.config["DATABASE"])
        connection.row_factory = sqlite3.Row
        g.db = connection
    return g.db


def close_db(_: Exception | None = None) -> None:
    """Close the database connection at the end of the request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    """Create the resources table if it does not yet exist."""
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS resources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subject TEXT NOT NULL,
            description TEXT,
            link TEXT NOT NULL
        );
        """
    )
    db.commit()


@app.before_request
def ensure_database() -> None:
    """Ensure the SQLite database and table are ready before each request."""
    init_db()


@app.teardown_appcontext
def teardown_db(exception: Exception | None) -> None:
    close_db(exception)


@app.route("/")
def index():
    """Landing page with a short introduction."""
    return render_template("index.html")


@app.route("/add", methods=["GET", "POST"])
def add_resource():
    """Display the add form and handle submissions."""
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        subject = request.form.get("subject", "").strip()
        description = request.form.get("description", "").strip()
        link = request.form.get("link", "").strip()

        if not title or not subject or not link:
            flash("Please fill in the title, subject, and link.", "error")
            return render_template(
                "add_resource.html",
                subjects=SUBJECT_CHOICES,
                form_data=request.form,
            )

        db = get_db()
        db.execute(
            "INSERT INTO resources (title, subject, description, link) VALUES (?, ?, ?, ?)",
            (title, subject, description, link),
        )
        db.commit()
        flash("Resource added successfully!", "success")
        return redirect(url_for("list_resources"))

    return render_template("add_resource.html", subjects=SUBJECT_CHOICES, form_data={})


@app.route("/resources")
def list_resources():
    """List all resources, optionally filtered by subject."""
    selected_subject = request.args.get("subject", "all")
    db = get_db()

    # Query resources with an optional subject filter
    query = "SELECT * FROM resources"
    params: tuple[str, ...] = ()
    if selected_subject != "all":
        query += " WHERE subject = ?"
        params = (selected_subject,)
    query += " ORDER BY id DESC"

    resources = db.execute(query, params).fetchall()

    # Collect unique subjects from the database and merge with defaults for the filter UI
    db_subjects = [row[0] for row in db.execute("SELECT DISTINCT subject FROM resources ORDER BY subject")]
    subjects = sorted(set(SUBJECT_CHOICES + db_subjects))

    return render_template(
        "resources.html",
        resources=resources,
        subjects=subjects,
        selected_subject=selected_subject,
    )


@app.post("/resources/delete/<int:resource_id>")
def delete_resource(resource_id: int):
    """Delete a single resource and redirect back to the list."""
    db = get_db()
    db.execute("DELETE FROM resources WHERE id = ?", (resource_id,))
    db.commit()
    flash("Resource removed.", "info")
    return redirect(url_for("list_resources"))


if __name__ == "__main__":
    # Running with app.run is fine for development; use a WSGI server for production.
    app.run(debug=True)
