"""Four distinct model-driven roles; all calls are synchronous and inspectable."""
import json
from config import get_model

ROLE_INSTRUCTIONS = {
 "destination": "You are a destination researcher. Use ONLY supplied search excerpts. Recommend realistic attractions with source URLs. If no evidence, say unverified. Do not invent hours, fares, or availability.",
 "transport": "You are a transport researcher. Explain plausible travel modes based ONLY on supplied search excerpts. No fake schedules or quoted prices. Distinguish uncertain availability.",
 "budget": "You are a budget analyst. Interpret the exact calculator output and assumptions. Do not alter arithmetic. Identify gaps and whether user budget is exceeded. No fabricated prices.",
 "itinerary": "You are an itinerary coordinator. Produce a markdown day-by-day plan for exactly the requested days, using prior research and budget. Clearly label ESTIMATED costs as assumptions; never invent live prices, schedules, or confirmed bookings. Include actual provided source URLs, an expense breakdown and caveats. If over budget, suggest lower-cost alternatives but preserve the calculator total as supplied. No bookings or payments."
}

def ask_agent(role: str, context: dict) -> str:
    prompt = json.dumps(context, ensure_ascii=False, default=str)[:22000]
    response = get_model().invoke([("system", ROLE_INSTRUCTIONS[role]), ("human", prompt)])
    content = response.content
    return content if isinstance(content, str) else str(content)
