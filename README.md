# MediSchedule
A local appointment management prototype created with AI assistance for a technical internship assessment. Python 3.10+ recommended. No external dependencies.

## Run on Windows
Open the extracted MediSchedule folder in VS Code. Open Terminal > New Terminal. Run `python app.py` (or `py app.py`). Open http://127.0.0.1:8000 in your browser. Stop with Ctrl+C. SQLite creates appointments.db automatically.

## Features
Create, view, edit and cancel appointments; search by patient or doctor; filter by status; dashboard totals; server-side validation and database-level prevention of identical active doctor/time bookings. Cancelled slots can be rebooked. Uses local time.

## Testing
Run `python -m unittest -v` (or `py -m unittest -v`). Tests use temporary databases. Manually book a fictional patient for tomorrow, try the same doctor/time again, edit status, filter, cancel, rebook, and refresh to verify persistence.

## Architecture
index.html uses HTML/CSS/JavaScript and fetch to call the JSON endpoints in app.py. The Python HTTP server validates inputs and uses parameterized SQLite queries. A partial unique index enforces active slot uniqueness. No Flask dependency: the development environment could not install Flask, so the standard library was used instead.

## Limitations
Local demonstration only; no authentication, authorization, encryption, clinical integration, reminders, timezone handling or duration-based overlap detection. No real patient data. Python's built-in HTTP server is not suitable for production.
