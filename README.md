# 🧠 IntelliSupport Env 2.0

**IntelliSupport Env** is a highly polished, offline, entirely deterministic, OpenEnv-compliant simulation environment built for evaluating Customer Support AI agents. It is engineered from the ground up to provide reliable testing, edge-case tracking, and hackathon-winning demonstrations without relying on any external APIs or cloud models.

## 🌟 Key Features

*   **OpenEnv Compliant Core**: Designed following standard agent-environment RL loops employing explicit `.reset()`, `.step(action)`, and `.state()` methods.
*   **Explainable AI (XAI)**: The `RuleBasedAgent` intrinsically determines *why* it chose a specific action based on intent, displaying the exact parsed reasoning in an expandable UI block after every single step.
*   **Dynamic Shaping Rewards**: Mathematical continuous feedback loops. The environment actively penalizes logic loops (-0.5), invalid/useless system operations (-0.3), and rewards optimal procedural flow (+1.0).
*   **Customer Frustration Engine**: Simulated customers possess volatile internal states for anger/frustration. Making poor agent decisions repeatedly triggers dynamic dialogue changes, and eventually a terminal system failure (-1.0).
*   **Advanced Web Dashboard**: A stunning, locally hosted multi-column Streamlit UI complete with real-time telemetry, conversational memory mappings, interactive manual controls, and automated playback.
*   **Deterministic Evaluation Grader**: Post-resolution heuristics calculate a hard performance score (0.0 to 1.0) based on action accuracy, turn efficiency, and frustration minimization.

## 📂 Modular Architecture

*   **`app.py`**: The Streamlit frontend framing the entire simulation inside an interactive Web UI / Cockpit.
*   **`environment.py`**: The strictly isolated OpenEnv state-engine tracking reward mechanics, penalties, and customer conversation states.
*   **`agent.py`**: NLP/Rule-based expert bot utilizing priority string parsing to act deterministically and reliably.
*   **`models.py`**: Strong data-typing schemas (Observations, Actions, Task profiles).
*   **`tasks.py`**: Instantiates dynamic, multi-stage edge cases (e.g. *Easy*: Status Checks, *Medium*: Missing Parts, *Hard*: Delays & Angry Escalations).
*   **`grader.py`**: Final mathematical evaluation combining efficiency, penalty impacts, and accuracy into a single performance metric.
*   **`logger.py`**: Native JSON tracker capturing state transitions and RL rewards for external data visualization.
*   **`main.py`**: Strict CLI wrapper for lightweight, headless terminal deployments.

---

## 🚀 Getting Started

The platform runs purely on local Python and relies on zero external AI endpoint keys. It is built to run anywhere, anytime.

### 1. Requirements

Install the web interface library using pip:

```bash
pip install streamlit
```

*(Note: Ensure you are running Python 3.8+)*

### 2. Execution (Web UI)

To launch the graphical dashboard and interact with the AI logic live:

```bash
streamlit run app.py
```

### 3. Usage Modes

1.  **Manual Mode (You Play Agent)**: Skip the AI! You select the best operational steps via on-screen buttons to resolve the customer's issues and attempt to score a perfect 1.0 Grader Score yourself!
2.  **Auto Simulation**: Launch the deterministic `RuleBasedAgent` against the environment and watch it flawlessly dismantle customer escalation sequences autonomously with visual explanation tracking.
3.  **Headless Terminal**: Run `python main.py --mode interactive` directly in your bash shell if you don't want to use the web interface.

---

*Designed for high-impact AI/Systems Engineering Hackathons.*
