import os
import random
import sqlite3
from datetime import datetime
from flask import Flask, render_template_string, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "hackathon-secret-2026")
DB_PATH = "/tmp/complaints.db"

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Online Complaint Portal</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
  <style>
    body { background-color: #f4f6f9; }
    .hero { background: linear-gradient(135deg, #0d6efd, #0b5ed7); color: white; padding: 1.5rem 0; }
    .card-box { border: none; border-radius: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }
    .badge-Pending { background-color: #dc3545; }
    .badge-In-Progress { background-color: #fd7e14; }
    .badge-Resolved { background-color: #198754; }
  </style>
</head>
<body>
<div class="hero mb-4">
  <div class="container">
    <h2 class="mb-1">Online Complaint & Issue Resolution Portal</h2>
    <p class="mb-0 opacity-75">Raise complaints, track status by ID, and update resolution progress in real time.</p>
  </div>
</div>

<div class="container mb-5">
  {% with messages = get_flashed_messages(with_categories=true) %}
    {% if messages %}
      {% for category, message in messages %}
        <div class="alert alert-{{ category }} alert-dismissible fade show">
          {{ message }}
          <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
      {% endfor %}
    {% endif %}
  {% endwith %}

  <!-- Summary Counters -->
  <div class="row g-3 mb-4 text-center">
    <div class="col-6 col-md-3"><div class="card card-box p-3"><small class="text-muted">Total</small><h3 class="mb-0">{{ stats.total }}</h3></div></div>
    <div class="col-6 col-md-3"><div class="card card-box p-3"><small class="text-muted">Pending</small><h3 class="mb-0 text-danger">{{ stats.pending }}</h3></div></div>
    <div class="col-6 col-md-3"><div class="card card-box p-3"><small class="text-muted">In Progress</small><h3 class="mb-0 text-warning">{{ stats.progress }}</h3></div></div>
    <div class="col-6 col-md-3"><div class="card card-box p-3"><small class="text-muted">Resolved</small><h3 class="mb-0 text-success">{{ stats.resolved }}</h3></div></div>
  </div>

  <div class="row g-4">
    <!-- Left: Submit Complaint -->
    <div class="col-lg-4">
      <div class="card card-box p-4">
        <h5 class="mb-3">Raise a Complaint</h5>
        <form action="/submit" method="POST">
          <div class="mb-2">
            <label class="form-label">Your Name</label>
            <input type="text" name="name" class="form-control" placeholder="Enter your name" required />
          </div>
          <div class="mb-2">
            <label class="form-label">Email Address</label>
            <input type="email" name="email" class="form-control" placeholder="Enter your email" />
          </div>
          <div class="mb-2">
            <label class="form-label">Complaint Category</label>
            <select name="category" class="form-select" required>
              <option value="">Select category</option>
              <option>Water Supply</option>
              <option>Electricity & Power</option>
              <option>Road & Infrastructure</option>
              <option>Waste Management</option>
              <option>IT & Network</option>
              <option>General</option>
            </select>
          </div>
          <div class="mb-2">
            <label class="form-label">Priority</label>
            <select name="priority" class="form-select">
              <option>Low</option>
              <option selected>Medium</option>
              <option>High</option>
              <option>Urgent</option>
            </select>
          </div>
          <div class="mb-3">
            <label class="form-label">Complaint Description</label>
            <textarea name="description" rows="3" class="form-control" placeholder="Describe the issue..." required></textarea>
          </div>
          <button type="submit" class="btn btn-primary w-100">Submit Complaint</button>
        </form>
      </div>
    </div>

    <!-- Right: Manage & Resolve Complaints -->
    <div class="col-lg-8">
      <div class="card card-box p-4">
        <div class="d-flex flex-wrap justify-content-between align-items-center mb-3 gap-2">
          <h5 class="mb-0">Submitted Complaints</h5>
          <form method="GET" action="/" class="d-flex gap-2">
            <input type="text" name="q" value="{{ search_query }}" class="form-control form-control-sm" placeholder="Search ID, name, or text...">
            <select name="status" class="form-select form-select-sm" onchange="this.form.submit()">
              <option value="All" {% if status_filter=='All' %}selected{% endif %}>All Status</option>
              <option value="Pending" {% if status_filter=='Pending' %}selected{% endif %}>Pending</option>
              <option value="In Progress" {% if status_filter=='In Progress' %}selected{% endif %}>In Progress</option>
              <option value="Resolved" {% if status_filter=='Resolved' %}selected{% endif %}>Resolved</option>
            </select>
            <button class="btn btn-sm btn-outline-primary" type="submit">Filter</button>
          </form>
        </div>

        {% if complaints %}
          {% for c in complaints %}
          <div class="border rounded p-3 mb-3 bg-white">
            <div class="d-flex justify-content-between align-items-start flex-wrap gap-2">
              <div>
                <span class="fw-bold text-primary">{{ c.tracking_id }}</span>
                <span class="fw-bold ms-1">- {{ c.category }}</span>
                <span class="badge bg-dark ms-1">{{ c.priority }}</span>
              </div>
              <span class="badge badge-{{ c.status.replace(' ', '-') }}">{{ c.status }}</span>
            </div>

            <p class="mt-2 mb-1"><strong>Name:</strong> {{ c.name }} {% if c.email %}({{ c.email }}){% endif %}</p>
            <p class="mb-2"><strong>Description:</strong> {{ c.description }}</p>

            {% if c.admin_note %}
              <div class="alert alert-light border py-1 px-2 mb-2 small">
                <strong>Action / Resolution Note:</strong> {{ c.admin_note }}
              </div>
            {% endif %}

            <!-- Update Status / Delete Controls -->
            <div class="d-flex flex-wrap gap-2 align-items-center mt-2">
              <form action="/update/{{ c.id }}" method="POST" class="d-flex flex-wrap gap-2 flex-grow-1">
                <select name="status" class="form-select form-select-sm" style="width: auto;">
                  <option value="Pending" {% if c.status=='Pending' %}selected{% endif %}>Pending</option>
                  <option value="In Progress" {% if c.status=='In Progress' %}selected{% endif %}>In Progress</option>
                  <option value="Resolved" {% if c.status=='Resolved' %}selected{% endif %}>Resolved</option>
                </select>
                <input type="text" name="admin_note" value="{{ c.admin_note }}" class="form-control form-control-sm flex-grow-1" style="min-width: 180px;" placeholder="Add action or resolution note...">
                <button type="submit" class="btn btn-sm btn-success">Update Status</button>
              </form>
              <form action="/delete/{{ c.id }}" method="POST" onsubmit="return confirm('Delete this complaint?');">
                <button type="submit" class="btn btn-sm btn-outline-danger">Delete</button>
              </form>
            </div>
          </div>
          {% endfor %}
        {% else %}
          <p class="text-muted text-center py-4 mb-0">No complaints found. Submit one on the left!</p>
        {% endif %}
      </div>
    </div>
  </div>
</div>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
"""

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tracking_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT DEFAULT '',
            category TEXT NOT NULL,
            priority TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            admin_note TEXT DEFAULT '',
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

@app.route("/", methods=["GET"])
def index():
    status_filter = request.args.get("status", "All")
    search_query = request.args.get("q", "").strip()
    conn = get_db()
    query = "SELECT * FROM complaints WHERE 1=1"
    params = []
    if status_filter != "All":
        query += " AND status = ?"
        params.append(status_filter)
    if search_query:
        query += " AND (tracking_id LIKE ? OR name LIKE ? OR description LIKE ? OR category LIKE ?)"
        like_term = f"%{search_query}%"
        params.extend([like_term, like_term, like_term, like_term])
    query += " ORDER BY id DESC"
    complaints = conn.execute(query, params).fetchall()
    stats = {
        "total": conn.execute("SELECT COUNT(*) FROM complaints").fetchone()[0],
        "pending": conn.execute("SELECT COUNT(*) FROM complaints WHERE status='Pending'").fetchone()[0],
        "progress": conn.execute("SELECT COUNT(*) FROM complaints WHERE status='In Progress'").fetchone()[0],
        "resolved": conn.execute("SELECT COUNT(*) FROM complaints WHERE status='Resolved'").fetchone()[0],
    }
    conn.close()
    return render_template_string(HTML, complaints=complaints, stats=stats, status_filter=status_filter, search_query=search_query)

@app.route("/submit", methods=["POST"])
def submit():
    name = request.form.get("name", "").strip() or "Anonymous"
    email = request.form.get("email", "").strip()
    category = request.form.get("category", "General")
    priority = request.form.get("priority", "Medium")
    description = request.form.get("description", "").strip()
    if not description:
        flash("Please enter a complaint description.", "danger")
        return redirect(url_for("index"))
    tracking_id = f"CMP-{random.randint(1000, 9999)}"
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    conn = get_db()
    conn.execute(
        "INSERT INTO complaints (tracking_id, name, email, category, priority, description, status, created_at) VALUES (?, ?, ?, ?, ?, ?, 'Pending', ?)",
        (tracking_id, name, email, category, priority, description, created_at),
    )
    conn.commit()
    conn.close()
    flash(f"Complaint raised! Tracking ID: {tracking_id}", "success")
    return redirect(url_for("index"))

@app.route("/update/<int:complaint_id>", methods=["POST"])
def update_status(complaint_id):
    new_status = request.form.get("status", "Pending")
    admin_note = request.form.get("admin_note", "").strip()
    conn = get_db()
    conn.execute("UPDATE complaints SET status = ?, admin_note = ? WHERE id = ?", (new_status, admin_note, complaint_id))
    conn.commit()
    conn.close()
    flash(f"Status updated to {new_status}.", "info")
    return redirect(url_for("index"))

@app.route("/delete/<int:complaint_id>", methods=["POST"])
def delete_complaint(complaint_id):
    conn = get_db()
    conn.execute("DELETE FROM complaints WHERE id = ?", (complaint_id,))
    conn.commit()
    conn.close()
    flash("Complaint deleted.", "warning")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)

           
