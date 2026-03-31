import argparse
import time
from tasks import TASKS
from environment import CustomerSupportEnv
from agent import RuleBasedAgent
from grader import DeterministicGrader
from logger import SimulationLogger
from models import Action

def run(mode="demo"):
    logger = SimulationLogger()
    grader = DeterministicGrader()
    
    print("=======================================")
    print(" IntelliSupport Env 2.0 Initialization")
    print("=======================================")
    print(f"Mode: {mode.upper()}\n")
    if mode == "demo":
        time.sleep(1)
        
    for level, task in TASKS.items():
        if mode == "demo":
            time.sleep(1)
        print(f"\n--- Starting Task: {level.upper()} ---")
        print(f"Description: {task.description}\n")
        
        env = CustomerSupportEnv(task)
        agent = RuleBasedAgent()
        obs = env.reset()
        
        total_reward = 0.0
        while not obs.is_done:
            print(f"[Customer | Frustration: {obs.context['frustration']}] {obs.user_message}")
            if mode == "demo":
                time.sleep(1)
                
            if mode == "interactive":
                print("\nChoose System Action: ")
                print("1: CHECK_ORDER\n2: CHECK_INVENTORY\n3: REQUEST_PHOTO\n4: PARTIAL_REFUND\n5: OFFER_PARTIAL\n6: ESCALATE\n7: APOLOGIZE\n8: CLARIFY\n0: NONE")
                action_map = {"1": "CHECK_ORDER", "2": "CHECK_INVENTORY", "3": "REQUEST_PHOTO", "4": "PARTIAL_REFUND", "5": "OFFER_PARTIAL", "6": "ESCALATE", "7": "APOLOGIZE", "8": "CLARIFY", "0": "NONE"}
                sys_action_idx = input("Action (0-8): ")
                sys_act = action_map.get(sys_action_idx, "NONE")
                resp = input("Agent Response: ")
                action = Action(response_text=resp, system_action=sys_act)
            else:
                action = agent.act(obs)
                
            print(f"\033[94m[Agent | Action: {action.system_action}]\033[0m {action.response_text}")
            
            obs, reward, done, info = env.step(action)
            total_reward += reward
            logger.log_step(task.id, obs.turn_count, action, reward, obs.context["customer_state"])
            
            print(f"\033[92m-> Step Reward: {reward:.2f}\033[0m\n")
            if mode == "demo":
                time.sleep(1)
                
        state = env.state()
        score = grader.grade(state)
        
        print("====== TASK COMPLETED ======")
        print(f"Total Steps: {state['turn_count']}")
        print(f"Total Cumulative Reward: {total_reward:.2f}")
        print(f"Task Status: {info['status']}")
        print(f"Efficiency Grader Score (0.0-1.0): {score}")
        print("============================\n")
        
        logger.log_step(task.id, obs.turn_count, None, total_reward, obs.context["customer_state"], info['status'])
        
        if mode in ["interactive", "demo"] and level != "hard":
            input("Press Enter to continue to next task...")
            
    print(f"All runs completed. Logs saved to {logger.log_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", type=str, choices=["demo", "interactive", "quiet"], default="demo", help="Execution mode")
    args = parser.parse_args()
    
    # Try importing colorama to handle Windows cmd ANSI colors
    try:
        import colorama
        colorama.init()
    except ImportError:
        pass
        
    run(args.mode)
