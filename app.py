
from flask import Flask, request, redirect, url_for, render_template_string
import os

app = Flask(__name__)

complaints = []
next_id = 1

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Online Complaint Portal</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            font-family: Arial, sans-serif;
            background: #f1f5f9;
            margin: 0;
            color: #1e293b;
        }
        header {
            background: #123b63;
            color: white;
            text-align: center;
            padding: 25px;
        }
        .container {
            max-width: 850px;
            margin: 30px auto;
            padding: 20px;
        }
        .card {
            background: white;
            padding: 25px;
            border-radius: 12px;
            margin-bottom: 20px;
            box-shadow: 0 2px 8px #0001;
        }
        input, select, textarea {
            width: 100%;
            padding: 12px;
            margin: 8px 0 16px;
            box-sizing: border-box;
            border: 1px solid #cbd5e1;
            border-radius: 6px;
        }
        button {
            background: #1677c8;
            color: white;
            border: none;
            padding: 12px 20px;
            border-radius: 6px;
            cursor: pointer;
        }
        button:hover { background: #0d5594; }
        .complaint {
            border-bottom: 1px solid #ddd;
            padding: 15px 0;
        }
        .status { color: #1677c8; font-weight: bold; }
        footer {
            text-align: center;
            padding: 20px;
            color: #64748b;
        }
    </style>
</head>
<body>
<header>
    <h1>Online Complaint Portal</h1>
    <p>Raise your complaints. Track your concerns.</p>
</header>

<div class="container">
    <div class="card">
        <h2>Submit a Complaint</h2>
        <form method="POST" action="/submit">
            <label>Your Name</label>
            <input type="text" name="name" required>

            <label>Email Address</label>
            <input type="email" name="email" required>

            <label>Complaint Category</label>
            <select name="category" required>
                <option value="">Select category</option>
                <option>Water Supply</option>
                <option>Electricity</option>
                <option>Roads</option>
                <option>Sanitation</option>
                <option>Other</option>
            </select>

            <label>Complaint Description</label>
            <textarea name="description" rows="4" required></textarea>

            <button type="submit">Submit Complaint</button>
        </form>
    </div>

    <div class="card">
        <h2>Submitted Complaints</h2>
        {% if complaints %}
            {% for c in complaints %}
            <div class="complaint">
                <h3>Complaint #{{ c.id }} - {{ c.category }}</h3>
                <p><b>Name:</b> {{ c.name }}</p>
                <p><b>Description:</b> {{ c.description }}</p>
                <p class="status">Status: {{ c.status }}</p>
            </div>
            {% endfor %}
        {% else %}
            <p>No complaints submitted yet.</p>
        {% endif %}
    </div>
</div>

<footer>Online Complaint Portal | Hackathon Project</footer>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML, complaints=complaints)

@app.route("/submit", methods=["POST"])
def submit():
    global next_id

    complaint = {
        "id": next_id,
        "name": request.form["name"],
        "email": request.form["email"],
        "category": request.form["category"],
        "description": request.form["description"],
        "status": "Pending"
    }

    complaints.append(complaint)
    next_id += 1

    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
