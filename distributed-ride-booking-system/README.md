# Distributed Ride Booking System

A distributed systems simulation project that models how ride-booking platforms handle requests across multiple backend nodes.

## Overview

This project demonstrates core Distributed Systems concepts using a multi-node ride booking architecture inspired by real-world platforms like Uber and Ola.

The system simulates how backend nodes coordinate, synchronize, and maintain consistency when handling ride requests.

---

## Distributed Concepts Implemented

- Client–Server Architecture
- Load Balancing
- Replication and Data Consistency
- Mutual Exclusion (Ricart–Agrawala Algorithm)
- Clock Synchronization (Berkeley Algorithm)
- Deadlock Simulation

---

## Project Structure

- `ui_gateway.py` → Main application server
- `load_balancer.py` → Distributes requests among nodes
- `node_services.py` → Backend node logic
- `database.py` → Database handling
- `ride_system.db` → SQLite database
- `templates/` → HTML files
- `static/` → CSS and JavaScript files
- `requirements.txt` → Project dependencies

---

## Tech Stack

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript

---

## How to Run

1. Install dependencies:
pip install -r requirements.txt

2. Start the server:
python ui_gateway.py

3. Open your browser and go to:
http://localhost:5000