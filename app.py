import streamlit as st
import time
from models import Action
from tasks import TASKS
from environment import CustomerSupportEnv
from agent import RuleBasedAgent
from grader import DeterministicGrader

# Output Optimization: Clean Page Configuration
st.set_page_config(page_title="IntelliSupport Env 2.0", page_icon="🧠", layout="wide")

st.markdown("<h1 style='text-align: center; color: #2C3E50;'>🧠 IntelliSupport Env </h1>", unsafe_allow_html=True)
st.markdown("<h3 style='text-align: center; color: #2980B9;'>AI Customer Support Simulation Dashboard</h3>", unsafe_allow_html=True)
st.divider()

# Session State Initialization mapping
if "env" not in st.session_state:
    st.session_state.env = None
    st.session_state.agent = None
    st.session_state.grader = None
    st.session_state.obs = None
    st.session_state.history = []
    st.session_state.task_id = "easy"
    st.session_state.total_reward = 0.0
    st.session_state.auto_run = False

# Sidebar Config
with st.sidebar:
    st.header("⚙️ Core Controls")
    selected_task = st.selectbox("🎯 Select Task Scenario:", ["Easy", "Medium", "Hard"])
    run_mode = st.radio("🤖 Execution Mode:", ["Manual (You play Agent)", "Interactive AI (Wait for click)", "Auto Simulation"])

def init_env():
    task_key = selected_task.lower()
    task = TASKS[task_key]
    st.session_state.env = CustomerSupportEnv(task)
    st.session_state.agent = RuleBasedAgent()
    st.session_state.grader = DeterministicGrader()
    st.session_state.obs = st.session_state.env.reset()
    st.session_state.history = []
    st.session_state.task_id = task_key
    st.session_state.total_reward = 0.0
    st.session_state.auto_run = False
    
    st.session_state.history.append({
        "role": "customer", 
        "text": st.session_state.obs.user_message
    })

# Reinitialize if mismatch or hit reset
if st.sidebar.button("🔄 Reset Environment", use_container_width=True) or st.session_state.env is None or st.session_state.task_id != selected_task.lower():
    init_env()

if "Auto" in run_mode and not st.session_state.obs.is_done:
    if st.sidebar.button("▶️ Run Full Auto Simulation", type="primary", use_container_width=True):
        st.session_state.auto_run = True

st.sidebar.divider()

# Advanced Performance Dashboard (Sidebar Live Metrics)
st.sidebar.markdown("### 📈 Live Telemetry")
if st.session_state.obs:
    frust = st.session_state.obs.context.get('frustration', 0)
    st.sidebar.metric("🔄 Turn Number", st.session_state.obs.turn_count)
    st.sidebar.metric("🏆 Cumulative Reward", f"{st.session_state.total_reward:.2f}")
    st.sidebar.metric("😡 Frustration Level", frust, delta=f"{frust}/3 Max" if frust > 0 else "Normal", delta_color="inverse")

# Main UX splitting
col_chat, col_dash = st.columns([2, 1])

def process_step(action_obj):
    new_obs, reward, done, info = st.session_state.env.step(action_obj)
    
    # Smart Error Handling: Toast visual popups for penalties
    if reward < 0:
        msg = "⚠️ Invalid Action Detected!" if reward == -0.3 else "⚠️ LOOP DETECTED! Repeating identical action penalised."
        st.toast(f"{msg} Penalty: {reward}", icon="⚠️")
        
    st.session_state.total_reward += reward
    st.session_state.history.append({
        "role": "agent", 
        "text": action_obj.response_text, 
        "action": action_obj.system_action,
        "reasoning": action_obj.reasoning,
        "reward": reward
    })
    
    if not done:
        st.session_state.history.append({
            "role": "customer",
            "text": new_obs.user_message
        })
    st.session_state.obs = new_obs

# --- Chat Interface Column ---
with col_chat:
    st.markdown("### 💬 Memory Visualizer")
    chat_container = st.container(height=550)
    
    with chat_container:
        for msg in st.session_state.history:
            if msg["role"] == "customer":
                with st.chat_message("user", avatar="👤"):
                    st.markdown(f"**Customer:** {msg['text']}")
            elif msg["role"] == "agent":
                with st.chat_message("assistant", avatar="🤖"):
                    st.markdown(f"**Support Agent:** {msg['text']}")
                    st.markdown(f"<span style='color:grey; font-size:12px;'>⚙️ Action <b>[{msg.get('action', 'NONE')}]</b>  |  🎯 Step Reward: {msg.get('reward', 0):.2f}</span>", unsafe_allow_html=True)
                    
                    # Explainable AI Expandable
                    if msg.get("reasoning"):
                        with st.expander("💡 View AI Logic Reason"):
                            st.info(f"**Keyword Intent Parser:** {msg['reasoning']}")

# --- Dashboard & Controls Column ---
with col_dash:
    obs = st.session_state.obs

    if obs and obs.is_done:
        st.markdown("### 📑 Final Analysis Report")
        state = st.session_state.env.state()
        score = st.session_state.grader.grade(state)
        
        status = state['score_metrics']['frustration'] < TASKS[st.session_state.task_id].max_frustration
        
        if status and score >= 0.8:
            st.success("✅ **STATUS:** SUCCESSFUL RESOLUTION", icon="🎓")
            if 'balloons' not in st.session_state:
                st.balloons()
                st.session_state.balloons = True
        else:
            st.error("❌ **STATUS:** CRITICAL FAILURE (Customer Exited / Angry)", icon="🚨")
            
        with st.container(border=True):
            st.metric("Efficiency Grader Score", f"{score * 100:.0f}%")
            st.metric("Total Trajectory Steps", state['turn_count'])
            st.metric("Total Reward Gathered", f"{st.session_state.total_reward:.2f}")
            
    else:
        st.markdown("### 🕹️ Action Interface")
        
        if "Manual" in run_mode:
            st.caption("You are in control. Select the optimal System Action.")
            
            actions_list = [
                ("CHECK_ORDER", "🔍 Check Order"), ("REQUEST_PHOTO", "📸 Ask Photo"), 
                ("ISSUE_REFUND", "💸 Refund"), ("REQUIRE_RETURN", "📦 Require Return"), 
                ("ESCALATE", "⚠️ Escalate"), ("APOLOGIZE", "🙏 Apologize"), 
                ("CLARIFY", "❓ Clarify"), ("PARTIAL_REFUND", "✂️ Partial Ref"),
                ("CHECK_INVENTORY", "📋 Inv Check"), ("OFFER_PARTIAL", "🤝 Offer Partial"),
                ("NONE", "🤷 Rephrase")
            ]
            
            manual_responses = {
                "CHECK_ORDER": "Let me check the status of your order.",
                "REQUEST_PHOTO": "Please provide a photo of the item.",
                "ISSUE_REFUND": "I am issuing a full refund to your account now.",
                "REQUIRE_RETURN": "Please return the item before we can proceed.",
                "ESCALATE": "I am escalating this ticket to a human manager.",
                "APOLOGIZE": "I sincerely apologize for the inconvenience caused.",
                "CLARIFY": "Could you please clarify what you mean?",
                "PARTIAL_REFUND": "I am issuing a partial refund.",
                "CHECK_INVENTORY": "Let me investigate the missing item in inventory.",
                "OFFER_PARTIAL": "Would you accept a partial refund instead?",
                "NONE": "Can you please rephrase that?"
            }

            for i in range(0, len(actions_list), 2):
                col_btn1, col_btn2 = st.columns(2)
                
                act_id_1, act_label_1 = actions_list[i]
                if col_btn1.button(act_label_1, use_container_width=True):
                    action = Action(response_text=manual_responses.get(act_id_1), system_action=act_id_1, reasoning="Manual User Override Intervention.")
                    process_step(action)
                    st.rerun()

                if i+1 < len(actions_list):
                    act_id_2, act_label_2 = actions_list[i+1]
                    if col_btn2.button(act_label_2, use_container_width=True):
                        action = Action(response_text=manual_responses.get(act_id_2), system_action=act_id_2, reasoning="Manual User Override Intervention.")
                        process_step(action)
                        st.rerun()
                        
        elif "Interactive" in run_mode:
            st.info("Agent is waiting for authorization to process NLP Turn.")
            if st.button("🤖 Let AI Process Step", type="primary", use_container_width=True):
                action = st.session_state.agent.act(obs)
                process_step(action)
                st.rerun()
        else:
            st.info("Auto-Simulation Mode is active. Click Play on sidebar to run automatically.")

# Handling Auto-run sleeping and looping externally from buttons
if st.session_state.get('auto_run', False) and not st.session_state.obs.is_done:
    time.sleep(1.2) # Smooth delay for presentation!
    action = st.session_state.agent.act(st.session_state.obs)
    process_step(action)
    st.rerun()
