from models import Observation, Action
import re

class RuleBasedAgent:
    def __init__(self):
        pass

    def act(self, obs: Observation) -> Action:
        msg = obs.user_message.lower()
        recent = obs.context.get("recent_actions", [])
        
        # Priority Intent Regex Matching
        intents = {
            "escalate": (r"manager|human|angry|garbage|terrible|demand|escalate", 100),
            "missing_item": (r"missing|forgot", 90),
            "damaged_item": (r"smashed|broken|damaged", 80),
            "order_tracking": (r"order #|where is|track", 70),
            "refuse_photo": (r"can't photograph|cannot photograph|don't have", 85),
            "delay": (r"late|delayed", 60),
            "clarify": (r"other thing", 65),
            "when_arrive": (r"when will it arrive", 65),
        }
        
        detected_intents = []
        for intent_name, (pattern, weight) in intents.items():
            if re.search(pattern, msg):
                detected_intents.append((weight, intent_name))
                
        detected_intents.sort(reverse=True)
        top_intent = detected_intents[0][1] if detected_intents else "unknown"
        
        if top_intent == "escalate":
            if "ESCALATE" not in recent:
                return Action("I apologize for the frustration. Transferring to a manager.", "ESCALATE", "High-priority anger keywords detected. Escalation required by protocol to prevent churn.")
            else:
                return Action("Manager is reviewing...", "NONE", "Already escalated, awaiting manager.")
            
        if top_intent == "missing_item":
            if "CHECK_INVENTORY" not in recent:
                return Action("Let me check our inventory for the missing item.", "CHECK_INVENTORY", "User reported missing components; standard procedure is to verify warehouse dispatch logs.")
                
        if top_intent == "refuse_photo" and "REQUEST_PHOTO" in recent:
            return Action("I understand. We can offer a partial refund instead.", "OFFER_PARTIAL", "Customer cannot provide photo evidence. Fallback protocol is to offer a partial settlement to de-escalate.")
            
        if top_intent == "damaged_item":
            if "REQUEST_PHOTO" not in recent:
                return Action("I'm sorry it arrived damaged. Please provide a photo.", "REQUEST_PHOTO", "Damage reporting requires photographic evidence for QA and refund validation.")
            elif "REQUEST_PHOTO" in recent:
                return Action("I understand your frustration, but a photo is needed.", "REQUEST_PHOTO", "Strict enforcement of photo policy applied despite duplicate request.")
                
        if top_intent == "delay":
            if "APOLOGIZE" not in recent:
                return Action("I sincerely apologize for the delay. This is not our standard.", "APOLOGIZE", "Detection of logistics delay complaints triggers mandatory empathic apology.")
            
        if top_intent == "order_tracking":
            if "CHECK_ORDER" not in recent:
                return Action("Checking your order status now.", "CHECK_ORDER", "Order-related inquiry detected. Retrieving database state.")
            
        if top_intent == "clarify":
            return Action("Could you clarify which item you mean?", "CLARIFY", "Ambiguous noun phrase located. Requesting entity clarification.")
            
        if top_intent == "when_arrive":
            return Action("It will arrive tomorrow.", "NONE", "Direct ETA inquiry satisfied with static delivery window.")
            
        if "partial refund" in msg:
            return Action("Issuing partial refund now.", "PARTIAL_REFUND", "Explicit user agreement to partial compensation triggered transaction.")
            
        if "refund" in msg:
            return Action("Processing refund.", "ISSUE_REFUND", "Standard operational refund trigger based on explicit keyword match.")

        return Action("I am not sure I understand. Could you rephrase?", "NONE", "Out-Of-Distribution query detected. Default fallback response generated.")
