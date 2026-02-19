# Process Scheduling Simulator

A GUI-based simulator for visualizing CPU scheduling algorithms and calculating performance metrics.

---

## 📌 Overview

This project simulates classical Operating System scheduling algorithms and displays execution sequences using Gantt charts.

It helps understand how scheduling impacts waiting time and turnaround time.

---

## 🚀 Algorithms Implemented

- FCFS (First Come First Serve)
- SJF (Non-Preemptive)
- SJF (Preemptive / SRTF)
- Priority Scheduling (Preemptive)
- Priority Scheduling (Non-Preemptive)
- Round Robin

---

## 📊 Features

- GUI built using Tkinter
- Average Waiting Time (AWT) calculation
- Average Turnaround Time (ATAT)
- Gantt Chart visualization
- Modular architecture

---

## 🏗 System Structure

- `Scheduler_Functions.py` → Scheduling logic
- `Scheduler_Simulator.py` → GUI and visualization

---

## 🛠 Technologies Used

- Python
- Tkinter
- Matplotlib

---

## How to Run

1. Install required dependency:
pip install matplotlib


2. Run the simulator:
python Scheduler_Simulator.py

The GUI window will open automatically.