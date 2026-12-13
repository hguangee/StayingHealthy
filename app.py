from datetime import datetime
from zoneinfo import ZoneInfo

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, parse_number, ACTIVITY_MULTIPLIERS, GOAL_ADJUSTMENTS, calculate_targets, sleep_score, sleep_duration, step_score, valid_time, valid_date

app = Flask(__name__)

app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

db = SQL("sqlite:///health.db")

def today_sg():
    return datetime.now(ZoneInfo("Asia/Singapore")).date().isoformat()


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        if not username:
            return apology("Username required", 400)
        elif not password:
            return apology("Password required", 400)
        elif confirmation != password:
            return apology("Password is not the same as confirmation", 400)

        try:
            new_id = db.execute("INSERT INTO users(username, password_hash) VALUES (?,?)", username, generate_password_hash(password))
        except (ValueError):
            return apology("Username already exist",400)

        session.clear()
        session["user_id"] = new_id
        return redirect("/goals")

    else:
        return render_template ("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear()

    if request.method == "POST":
        username = request.form.get("username").strip()
        password = request.form.get("password")

        if not username:
            return apology("must provide username", 403)

        if not password:
            return apology("must provide password", 403)

        rows = db.execute("SELECT * FROM users WHERE username = ?", username)

        if len(rows) != 1 or not check_password_hash(rows[0]["password_hash"], request.form.get("password")):
            return apology("Invalid username or password", 403)

        session["user_id"] = rows[0]["id"]

        return redirect("/")

    else:
        return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/goals", methods=["GET", "POST"])
@login_required
def goals():
    if request.method == "POST":
        sex = request.form.get("sex")
        weight = parse_number(request.form.get("weight"), 30, 300)
        height = parse_number(request.form.get("height"), 100, 250)
        age = parse_number(request.form.get("age"), 10, 120)
        activity_level = request.form.get("activity_level")
        aim = request.form.get("aim")

        if sex not in ("male", "female"):
            return apology("Please enter your sex", 403)
        if weight is None:
            return apology("Please enter a valid weight", 403)
        if height is None:
            return apology("Please enter a valid height", 403)
        if age is None:
            return apology("Please enter a valid age", 403)
        if activity_level not in ACTIVITY_MULTIPLIERS:
            return apology("Please enter your activity_level", 403)
        if aim not in GOAL_ADJUSTMENTS:
            return apology("Please enter your aim", 403)

        age = int(age)
        db.execute("UPDATE users SET sex = ?, weight = ?, height = ?, age = ?, activity_level = ?, aim = ? WHERE id = ?", sex, weight, height, age, activity_level, aim, session["user_id"])

        targets = calculate_targets(sex, weight, height, age, activity_level, aim)

        db.execute(
    """INSERT INTO goal_macro_new (user_id, maintenance, calories, protein, fats, carbs)
       VALUES (?, ?, ?, ?, ?, ?)""",
    session["user_id"], targets["maintenance"], targets["calories"],
    targets["protein_g"], targets["fat_g"], targets["carbs_g"],
)
        return redirect("/goals_end")

    else:
        return render_template("goals.html", activities=list(ACTIVITY_MULTIPLIERS), aims=list(GOAL_ADJUSTMENTS))

@app.route("/goals_end")
@login_required
def goals_end():
    rows = db.execute("SELECT * FROM goal_macro_new WHERE user_id = ? ORDER BY created_at DESC, id DESC LIMIT 1", session["user_id"])
    if not rows:
        return redirect("/goals")
    return render_template("goals_end.html", targets=rows[0])


@app.route("/")
@login_required
def index():
    rows = list(db.execute("SELECT date, steps, step_score, sleep_score, calories FROM daily_logs WHERE user_id = ? ORDER BY date DESC", session["user_id"]))

    rows2 = db.execute("SELECT calories FROM goal_macro_new WHERE user_id = ? ORDER BY created_at DESC LIMIT 1", session["user_id"])

    goal_calories = rows2[0]["calories"] if rows2 else None

    return render_template("index.html", rows = rows, goal_calories = goal_calories)


@app.route("/macros")
@login_required
def macros():
    return render_template("macros.html", today=today_sg())


@app.route("/macrocomp", methods=["GET", "POST"])
@login_required
def macrocomp():
    if request.method == "POST":
        calories = parse_number(request.form.get("calories"), 0, 20000)
        protein = parse_number(request.form.get("protein"), 0, 1000)
        carbs = parse_number(request.form.get("carbs"), 0, 2000)
        fat = parse_number(request.form.get("fats"), 0, 1000)

        if calories is None:
            return apology("calories must be a number between 0 and 20,000")
        if protein is None:
            return apology("protein must be a number between 0 and 1,000 g")
        if carbs is None:
            return apology("carbs must be a number between 0 and 2,000 g")
        if fat is None:
            return apology("fat must be a number between 0 and 1,000 g")

        db.execute("INSERT INTO daily_logs (user_id, date, calories, protein_g, carbs_g, fat_g) VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT(user_id, date) DO UPDATE SET calories = excluded.calories, protein_g = excluded.protein_g, carbs_g = excluded.carbs_g, fat_g = excluded.fat_g", session["user_id"], today_sg(), calories, protein, carbs, fat,)

        return redirect("/macrocomp")

    rows_daily = db.execute("SELECT calories, protein_g, fat_g, carbs_g FROM daily_logs WHERE user_id = ? AND date = ?", session["user_id"], today_sg())
    rows_goal = db.execute("SELECT calories, protein, fats, carbs FROM goal_macro_new WHERE user_id = ? ORDER BY created_at DESC LIMIT 1", session["user_id"])

    daily = rows_daily[0] if rows_daily else None
    goal = rows_goal[0] if rows_goal else None

    if daily and daily["calories"] is None:
        daily = None

    return render_template("/macrocomp.html", daily=daily, goal=goal)


@app.route("/daily", methods=["GET", "POST"])
@login_required
def daily():
    """GET: show the steps/sleep form. POST: validate, save, go to overview."""
    if request.method == "POST":
        day = request.form.get("date", "").strip()
        bedtime = request.form.get("bedtime", "").strip()
        wake_time = request.form.get("wake_time", "").strip()
        steps = parse_number(request.form.get("steps"), 0, 200000)

        if not valid_date(day):
            return apology("enter a valid date")
        if steps is None:
            return apology("steps must be between 0 and 200,000")
        if not valid_time(bedtime):
            return apology("enter a valid bedtime")
        if not valid_time(wake_time):
            return apology("enter a valid wake time")
        if bedtime == wake_time:
            return apology("bedtime and wake time can't be the same")

        # Only touches steps/sleep columns, so saved macros are left alone
        db.execute(
            """INSERT INTO daily_logs
               (user_id, date, steps, step_score, bedtime, wake_time, sleep_score)
               VALUES (?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(user_id, date) DO UPDATE SET
                   steps = excluded.steps,
                   step_score = excluded.step_score,
                   bedtime = excluded.bedtime,
                   wake_time = excluded.wake_time,
                   sleep_score = excluded.sleep_score""",
            session["user_id"], day, int(steps), step_score(steps),
            bedtime, wake_time, sleep_score(bedtime, wake_time),
        )

        flash("Steps and sleep saved!")
        return redirect("/")

    return render_template("daily.html", today=today_sg())


