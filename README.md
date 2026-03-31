# 🧠 IntelliSupport Env

**A production-grade, fully offline OpenEnv-compliant simulation environment for training and evaluating Customer Support AI agents.**

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![No External API](https://img.shields.io/badge/No_External_API-✔-success?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-22C55E?style=for-the-badge)

---

## 📌 Overview

**IntelliSupport Env** is a modular, deterministic simulation environment designed to benchmark and evaluate conversational AI agents on real-world customer support workflows — entirely offline, with zero external API dependencies.

It models an OpenEnv-style agent–environment loop where a rule-based agent processes customer queries, executes backend system actions, and receives continuous shaped rewards. Every decision made by the agent is fully explainable, logged, and graded by a deterministic scoring engine.

> Built following the standard **reset → step → state** reinforcement learning paradigm.

---

## ✨ Features

| Feature | Description |
|---|---|
| **OpenEnv Compliant** | Standard `reset()`, `step(action)`, `state()` API — compatible with RL agent evaluation pipelines |
| **Explainable AI (XAI)** | Every agent action includes a human-readable reasoning trace showing which keywords triggered which decision |
| **Shaped Reward System** | Continuous rewards for correct progress, penalties for loops and wrong actions, and a terminal completion bonus |
| **Customer Frustration Engine** | Customers have dynamic internal states — repeated agent failures trigger escalating dialogue and eventual session termination |
| **3 Task Difficulty Levels** | Easy (order tracking), Medium (missing item + partial refund), Hard (delayed + damaged + escalation) |
| **Deterministic Grader** | Scores agent performance 0.0–1.0 using action accuracy, turn efficiency, and frustration impact |
| **Streamlit Dashboard** | Full-featured web UI with live telemetry, chat history, manual controls, and auto-simulation playback |
| **JSON Session Logger** | Every step is logged to a structured JSON file for post-analysis or debugging |
| **Zero External APIs** | Completely offline — no cloud calls, no internet required |

---

## 🚀 Getting Started

### Prerequisites

- Python **3.8** or higher
- pip package manager

### Installation

**1.** Clone the repository and navigate into the project folder.

**2.** Install the only required dependency:

> `pip install streamlit`

**3.** Launch the web dashboard:

> `streamlit run app.py`

The dashboard will open automatically in your browser at `http://localhost:8501`.

---

## 💻 Usage

### 🌐 Web Dashboard

Launch `app.py` with Streamlit to open the full interactive UI. Inside the dashboard you can switch between three modes:

- **Manual Mode** — You take control as the support agent, selecting system actions step by step via on-screen buttons
- **Interactive AI Mode** — Authorize the `RuleBasedAgent` one turn at a time, inspecting its reasoning at each step
- **Auto Simulation Mode** — The agent runs the full episode autonomously with paced output, perfect for live demonstrations

### 💻 Headless Terminal

Run the simulation directly from the command line using `main.py` with an optional `--mode` flag:

- `--mode demo` — Auto-run with delays and formatted output
- `--mode interactive` — Manual CLI control, turn by turn
- `--mode quiet` — Silent auto-run for scripting or benchmarking

---

## 📁 Project Structure

| File | Role |
|---|---|
| `app.py` | Streamlit web dashboard — primary UI entry point |
| `main.py` | CLI entry point with demo, interactive, and quiet modes |
| `environment.py` | Core OpenEnv loop — reward engine, frustration tracking, state machine |
| `agent.py` | Rule-based NLP agent with priority intent parsing and XAI reasoning |
| `models.py` | Dataclass schemas — `Observation`, `Action`, `Task` |
| `tasks.py` | Predefined task scenarios for Easy, Medium, and Hard difficulties |
| `grader.py` | Deterministic post-episode evaluation engine |
| `logger.py` | JSON session logger for trajectory analysis |
| `logs/` | Auto-generated session logs (created at runtime) |

---

## 📊 Reward Structure

| Event | Reward |
|---|---|
| Correct system action — state advances | `+0.5` |
| Task resolved successfully | `+1.0` |
| Efficiency bonus (completed in optimal steps) | `+0.5` |
| Wrong or off-topic action | `-0.3` |
| Repeated action detected (loop) | `-0.5` |
| Turn limit exceeded without resolution | `-1.0` |
| Customer exits in frustration | `-1.0` |

---

## 🧩 System Architecture

The system is broken into four decoupled layers:

- **Agent Layer** — The `RuleBasedAgent` uses priority-weighted regex intent detection to select the most appropriate action and explains its decision in plain language.
- **Environment Layer** — `CustomerSupportEnv` manages the customer state machine, computes shaped rewards at every step, and tracks customer frustration levels.
- **Task Manager** — Predefined `Task` profiles define the customer's scripted turns, frustration responses, transition conditions, and expected action sequences.
- **Evaluation Layer** — The `DeterministicGrader` produces a final normalized score (0.0–1.0) after each episode based on accuracy, efficiency, and resolution outcome.

---

## 📜 License

Distributed under the **MIT License**.

---

<div align="center">
  <sub>Built with Python · Streamlit · Rule-Based NLP · OpenEnv Architecture</sub>
</div>
