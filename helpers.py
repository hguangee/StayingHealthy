from functools import wraps
from datetime import datetime

from flask import redirect, session

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function

from flask import render_template

def apology(message, code=400):
    return render_template("apology.html", code=code, message=message), code

def parse_number(value, minimum, maximum):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if number < minimum or number > maximum:
        return None
    return number

ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "very_active": 1.725,
    "extreme": 1.9,
}

GOAL_ADJUSTMENTS = {"lose": 0.85, "maintain": 1.0, "gain": 1.10}

def calculate_bmr(sex, weight_kg, height_cm, age):
    """Mifflin-St Jeor equation."""
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    return base + 5 if sex == "male" else base - 161

def calculate_maintenance(bmr, activity_level):
    return bmr * ACTIVITY_MULTIPLIERS[activity_level]

def calculate_targets(sex, weight_kg, height_cm, age, activity_level, goal):
    bmr = calculate_bmr(sex, weight_kg, height_cm, age)
    maintenance = calculate_maintenance(bmr, activity_level)
    calories = max(maintenance * GOAL_ADJUSTMENTS[goal], 1200)

    protein_g = 1.8 * weight_kg
    fat_g = (calories * 0.27) / 9
    carbs_g = (calories - protein_g * 4 - fat_g * 9) / 4

    return {
        "maintenance": round(maintenance),
        "calories": round(calories),
        "protein_g": round(protein_g),
        "fat_g": round(fat_g),
        "carbs_g": round(max(carbs_g, 0)),
    }


def step_score(steps, goal=10000):
    """0-100: percentage of a 10,000 step goal, capped at 100."""
    return min(100, round(steps / goal * 100))

def valid_date(value):
    """True if value is a real date like 2026-11-24."""
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except (TypeError, ValueError):
        return False


def valid_time(value):
    """True if value is a real time like 23:30."""
    try:
        datetime.strptime(value, "%H:%M")
        return True
    except (TypeError, ValueError):
        return False

def step_score(steps, goal=10000):
    """0-100: percentage of the step goal, capped at 100."""
    return min(100, round(steps / goal * 100))


def sleep_duration(bedtime, wake_time):
    """Hours slept. Times are 'HH:MM'. Handles sleeping past midnight."""
    bh, bm = map(int, bedtime.split(":"))
    wh, wm = map(int, wake_time.split(":"))
    minutes = (wh * 60 + wm) - (bh * 60 + bm)
    if minutes <= 0:
        minutes += 24 * 60
    return minutes / 60


def sleep_score(bedtime, wake_time):
    """0-100: full marks for 7-9 hours, scaled down outside that range."""
    hours = sleep_duration(bedtime, wake_time)
    if 7 <= hours <= 9:
        return 100
    if hours < 7:
        return max(0, round(100 - (7 - hours) * 20))
    return max(0, round(100 - (hours - 9) * 15))


