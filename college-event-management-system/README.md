# College Event Management System (CEMS)

A backend-powered web application for managing and registering college events.

## Overview

The College Event Management System allows students to view available events and register for them, while administrators can manage events through create, update, and delete operations.

The system uses a Python backend with SQLite for data storage.

---

## Features

### User Module
- View event listings
- Register for events

### Admin Module
- Create new events
- Update event details
- Delete events
- Manage participant registrations

---

## Project Structure

- `app.py` → Main application file
- `database.py` → Database handling logic
- `cems.db` → SQLite database
- `requirements.txt` → Project dependencies

---

## Tech Stack

- Python
- (Flask or backend framework used in app.py)
- SQLite
- HTML/CSS (for frontend templates if included)

---

## How to Run

1. Install dependencies: pip install -r requirements.txt

2. Run the application: python app.py

3. Open the link shown in the terminal (usually): http://localhost:5000/
