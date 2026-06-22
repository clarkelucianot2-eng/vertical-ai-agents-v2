"""Support ticket router — classifies and assigns tickets to the right team."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from vertical_agent import Agent, Input, KeywordClassifier

TEAMS = {
    "billing":      {"charged": 1.5, "refund": 1.5, "invoice": 1.0, "subscription": 1.0, "payment failed": 2.0, "credit card": 1.5, "billing": 1.5},
    "tech_support": {"bug": 1.5, "error": 1.0, "crash": 1.5, "not working": 1.5, "broken": 1.0, "404": 2.0, "500": 2.0, "login": 1.0},
    "sales":        {"upgrade": 1.5, "pricing": 1.0, "demo": 1.5, "enterprise": 1.5, "bulk": 1.0, "quote": 1.5},
    "onboarding":   {"how do i": 2.0, "getting started": 2.0, "setup": 1.0, "new account": 1.5, "import": 1.0, "invite team": 1.5},
    "account":      {"delete account": 2.0, "close account": 2.0, "change email": 1.5, "reset password": 2.0, "two factor": 1.5},
    "feature_request":{"feature request": 2.0, "would be nice": 1.5, "can you add": 1.5, "suggestion": 1.0, "missing": 0.5},
}

TEAM_RESPONSES = {
    "billing": "Hi! I'm from the billing team. Could you share the invoice number and last 4 digits of the card?",
    "tech_support": "Hi! I'm from tech support. Can you describe what happens, including any error codes?",
    "sales": "Hi! I'm from sales. I'd love to help you explore our plans. When works for a 15-min call?",
    "onboarding": "Hi! Welcome aboard. Let me walk you through setup — what's your team size?",
    "account": "Hi! I can help with that. Could you confirm the email on file?",
    "feature_request": "Thanks for the suggestion! I've logged it for the product team. Anything blocking you today?",
}

classifier = KeywordClassifier(TEAMS)


class SupportAgent(Agent):
    def classify(self, input_: Input):
        text = input_.text
        cat, conf = classifier.classify(text, default="general")
        reasoning = f"routed to {cat}"
        return cat, conf, reasoning


agent = SupportAgent(
    name="Support Ticket Router",
    input_schema={"text": str, "metadata": dict},
    output_schema={"category": str, "confidence": float},
)


def route_ticket(text: str) -> dict:
    result = agent.run(Input(text=text))
    return {
        "ticket_text": text[:200],
        "team": result.category,
        "confidence": result.confidence,
        "draft_reply": TEAM_RESPONSES.get(result.category, "Thanks! We'll get back to you within 24 hours."),
    }


if __name__ == "__main__":
    samples = [
        "I was charged twice for my subscription this month, please refund",
        "The app keeps crashing on mobile, error 500 every time",
        "I'd like to upgrade to enterprise, can I get a quote?",
        "How do I invite my team members?",
    ]
    for s in samples:
        print(json.dumps(route_ticket(s), indent=2))
        print("---")
