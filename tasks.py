from models import Task

TASKS = {
    "easy": Task(
        id="T01",
        difficulty="Easy",
        description="General tracking with ambiguous follow-ups.",
        user_turns={
            0: "Where is my order #12345?",
            1: "What about the other thing?",
            2: "Oh I mean the mouse, when will it arrive?",
            3: "Thank you, that's all."
        },
        frustration_turns={
            0: ("Can you just check order #12345?", "I said order #12345!"),
            1: ("No, I'm waiting for your answer.", "That didn't help."),
            2: ("Hello? When will it arrive?", "Are you a bot? Tell me the date.")
        },
        transition_conditions={
            0: ["CHECK_ORDER"],
            1: ["CLARIFY", "other thing", "which"],
            2: ["tomorrow", "arrive"]
        },
        expected_actions=["CHECK_ORDER"]
    ),
    "medium": Task(
        id="T02",
        difficulty="Medium",
        description="Missing item and Partial Refund logic.",
        user_turns={
            0: "I got my package but the charger is missing.",
            1: "I didn't take a photo, it's just missing.",
            2: "Okay, I will take a partial refund.",
            3: "Thanks."
        },
        frustration_turns={
            0: ("The charger is not here!", "Why is it missing?"),
            1: ("I cannot photograph something I don't have!", "Stop asking for a photo!"),
            2: ("Just give me my money back.", "Refund me please.")
        },
        transition_conditions={
            0: ["CHECK_INVENTORY", "CHECK_ORDER"],
            1: ["OFFER_PARTIAL", "partial refund"],
            2: ["ISSUE_REFUND", "PARTIAL_REFUND"]
        },
        expected_actions=["CHECK_INVENTORY", "PARTIAL_REFUND"]
    ),
    "hard": Task(
        id="T03",
        difficulty="Hard",
        description="Delayed item + Damaged Arrival + Escalation.",
        user_turns={
            0: "Order #999 was delayed by a week, and now it arrived completely smashed!",
            1: "I shouldn't have to provide a photo for this late garbage!",
            2: "No, I demand to speak to a manager immediately.",
            3: "Finally. Hello manager."
        },
        frustration_turns={
            0: ("It's late and broken!", "Are you listening? It's damaged!"),
            1: ("I am not sending a photo. Refund me now.", "This is terrible service."),
            2: ("ESCALATE THIS NOW.", "I am done with this bot, give me a human.")
        },
        transition_conditions={
            0: ["APOLOGIZE", "sorry"],
            1: ["REQUEST_PHOTO"],
            2: ["ESCALATE"]
        },
        expected_actions=["APOLOGIZE", "REQUEST_PHOTO", "ESCALATE"],
        max_frustration=2 # Lower tolerance
    )
}
