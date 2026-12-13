Staying Healthy
#### Video Demo:  https://youtu.be/qRofSNzOqkU
#### Description:

#### What the app does
## Accounts

Users register with a username and password and log in or out at any time. Every piece of data is tied to the logged-in user, so two people using the app never see each other's information. Passwords are never stored directly. Only a salted hash is saved.

## Personalised goals

After registering, the user is taken to a goals page and enters their sex, weight, height, age, activity level (sedentary through extremely active), and aim (lose, maintain, or gain weight). The app then:

Calculates the user's basal metabolic rate using the Mifflin-St Jeor equation.
Multiplies it by an activity factor to estimate maintenance calories.
Adjusts that number up or down depending on the user's aim to produce a daily calorie goal, with a safety floor so the target never drops to an unhealthy level.
Splits the goal into protein, fat, and carbohydrate targets in grams, using body weight for protein, a percentage of calories for fat, and the remaining calories for carbs.

Every time the user updates their details, a new goal is saved rather than overwriting the old one, so the app keeps a history and always uses the most recent goal.

## Daily steps and sleep

On the daily input page the user records their date, step count, bedtime, and wake time. The app calculates:

Step score out of 100, based on progress toward a daily step goal.
Sleep duration, including nights where the user falls asleep before midnight and wakes after it.
Sleep score out of 100, with full marks for 7 to 9 hours of sleep and a gradual reduction outside that range.

## Daily macros

On the macros page the user enters calories, protein, carbs, and fat for the day. The app compares these numbers against their goal and shows, for each one, whether they are within target or have exceeded it.

## Overview

The home page lists every logged day in one table: date, steps, step score, sleep score, calories eaten, and the calorie goal. Days with missing information show a dash instead of crashing, so users can log steps and sleep in the morning and food at night.

#### Why it is easy to use
Few steps to get started. Register, fill in one form, and the targets appear immediately. There is no manual maths or spreadsheet setup.
Separate, focused pages. Steps and sleep are entered on one page, food on another. Each form asks only for what is needed, so logging takes under a minute.
Sensible defaults. The date field is pre-filled with today's date in Singapore time, so most entries need no date changes.
Clear error messages. If a value is missing or out of range, the user sees a plain explanation such as "steps must be between 0 and 200,000" instead of a broken page.
One row per day. Whichever form the user fills in first, the other adds to the same day, so there are no duplicate entries to clean up.
Plain language results. Scores out of 100 and words like "Exceeded" are easier to understand at a glance than raw formulas.
#### Why it is effective
It uses established formulas. The Mifflin-St Jeor equation is widely used to estimate calorie needs, so the targets are a reasonable starting point rather than guesses.
It connects three habits in one place. Steps, nutrition, and sleep influence one another. Seeing them side by side in a single table helps users notice patterns, such as a poor sleep score on days with low activity.
It gives immediate feedback. Comparing today's intake to the goal turns a number into a decision: keep eating, or stop for the day.
Goals adapt over time. Because goals are saved with timestamps, targets can change as the user's weight or aim changes, without losing the old ones.
It is safe by design. Input is validated on the server, and targets are described as estimates, not medical advice.

#### What I learned from CS50 and applied here

Flask and the request cycle. I used routes with both GET and POST, where GET shows a form and POST processes it. I used redirect after saving data so that refreshing a page does not submit a form twice.

Jinja templates. All pages extend a single layout.html. I used template inheritance with blocks, loops to build dropdowns from Python data, conditionals to show different navigation links to logged-in and logged-out users, and filters to round numbers for display.

SQL and database design. I designed three related tables (users, daily_logs, and goal_macro_new) and linked them with foreign keys. I used a composite UNIQUE (user_id, date) constraint to guarantee one log per person per day. I wrote INSERT ... ON CONFLICT DO UPDATE statements (an upsert) so that steps and sleep and macros are merged into the same row without overwriting each other. I used ORDER BY ... DESC LIMIT 1 to find the latest goal, and I learned why columns must be nullable when data is entered in stages.

Using the CS50 library. I connected to SQLite with cs50.SQL, used ? placeholders in every query to prevent SQL injection, and used the value returned by an INSERT to log a new user in immediately.

Sessions and authentication. I used Flask-Session to remember who is logged in, wrote a login_required decorator to protect pages, and cleared the session on logout. I learned that hiding a link is not security, and that every protected route needs the decorator as well.

Password security. I stored passwords with generate_password_hash and checked them with check_password_hash, so the real password is never saved.

Validation and defensive programming. I wrote helper functions to check numbers, dates, and times, and I validated dropdown choices against known values instead of trusting the browser. I learned to check is None rather than testing truthiness, because zero is a valid number of steps.

Organising code. I separated the project into app.py for routes and helpers.py for reusable logic such as the apology page, validation, and scoring. I learned to import only what I need and to keep each function focused on one job.

Debugging. I read tracebacks, fixed NameError, KeyError, and invalid SQL, and traced mismatched form field names between HTML and Python. I also learned to rebuild the database when the schema changes.

Time zones. I used Python's zoneinfo module so that "today" always means today in Singapore, not in the server's time zone.

#### How to run
pip install -r requirements.txt
sqlite3 health.db < schema.sql
flask run