# BudgetVoyage

A Flask web app that recommends trips based on your budget, distance and duration.

## Features
- Search trips by city, budget, distance, duration and destination
- User register and login
- Save favourite trips
- Admin panel to add, edit and delete destinations

## Setup
1. Install Python 3.10 or later
2. `pip install -r requirements.txt`
3. `python app.py`
4. Open http://127.0.0.1:5000

## Admin
Register a user named `admin` to access `/admin`.
Set `ADMIN_USERNAME` and `SECRET_KEY` as environment variables in production.

## Tech stack
Flask, Flask-SQLAlchemy, Flask-Login, SQLite, HTML, CSS