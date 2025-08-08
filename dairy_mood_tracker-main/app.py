# app.py
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_pymongo import PyMongo
from bson.objectid import ObjectId
from datetime import datetime
from config import MONGO_URI, DB_NAME, SECRET_KEY
from utils.auth import login_required, hash_password, check_password

app = Flask(__name__)
app.secret_key = SECRET_KEY

app.config["MONGO_URI"] = MONGO_URI + DB_NAME
mongo = PyMongo(app)

# Home
@app.route("/")
def home():
    return render_template("base.html")

# Register
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        users = mongo.db.users
        existing_user = users.find_one({"username": request.form["username"]})
        if existing_user:
            flash("Username already exists")
            return redirect(url_for("register"))
        hashed_pw = hash_password(request.form["password"])
        users.insert_one({
            "username": request.form["username"],
            "password": hashed_pw
        })
        flash("Registration successful! Please log in.")
        return redirect(url_for("login"))
    return render_template("register.html")

# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        users = mongo.db.users
        user = users.find_one({"username": request.form["username"]})
        if user and check_password(request.form["password"], user["password"]):
            session["user"] = user["username"]
            return redirect(url_for("dashboard"))
        flash("Invalid credentials")
    return render_template("login.html")

# Logout
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("home"))

# Dashboard (List of diary entries)
@app.route("/dashboard")
@login_required
def dashboard():
    entries = list(mongo.db.entries.find({"author": session["user"]}))
    return render_template("dashboard.html", entries=entries)

# Create new entry
@app.route("/new", methods=["GET", "POST"])
@login_required
def new_entry():
    if request.method == "POST":
        mood = request.form.get("mood")
        content = request.form.get("content")
        mongo.db.entries.insert_one({
            "author": session["user"],
            "mood": mood,
            "content": content,
            "date": datetime.now()
        })
        return redirect(url_for("dashboard"))
    return render_template("new_entry.html")

# View single entry
@app.route("/view/<entry_id>")
@login_required
def view_entry(entry_id):
    entry = mongo.db.entries.find_one({"_id": ObjectId(entry_id)})
    return render_template("view_entry.html", entry=entry)

# Mood Analytics
@app.route("/mood-analytics")
@login_required
def mood_analytics():
    pipeline = [
        {"$match": {"author": session["user"]}},
        {"$group": {"_id": "$mood", "count": {"$sum": 1}}}
    ]
    mood_data = list(mongo.db.entries.aggregate(pipeline))
    moods = [m["_id"] for m in mood_data]
    counts = [m["count"] for m in mood_data]
    return render_template("mood_analytics.html", moods=moods, counts=counts)

if __name__ == "__main__":
    app.run(debug=True)
