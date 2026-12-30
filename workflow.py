"""LangGraph orchestration with observable shared state, tool traces, and safe failures."""
from typing import TypedDict, Any
from datetime import datetime, timezone
from langgraph.graph import StateGraph, START, END
from agents import ask_agent
from tools import web_search, weather_forecast, calculate_budget

class TripState(TypedDict, total=False):
    request: dict
    research: str
    transport: str
    budget_summary: str
    cost: dict
    itinerary: str
    search_evidence: list
    transport_evidence: list
    weather: dict
    trace: list
    warnings: list
    status: str

def event(node, kind, status, detail=""):
    return {"at_utc": datetime.now(timezone.utc).isoformat(), "node": node, "event": kind, "status": status, "detail": str(detail)[:250]}

def add(state, node, kind, status, detail=""):
    return list(state.get("trace", [])) + [event(node, kind, status, detail)]

def destination_node(s):
    q = s["request"]
    query = f'{q["destination"]} tourist attractions things to do official tourism'
    trace = add(s, "destination", "tool:web_search", "called", query)
    warnings = list(s.get("warnings", []))
    try:
        evidence = web_search(query)
        trace += [event("destination", "tool:web_search", "ok", f'{len(evidence)} results')]
    except Exception as e:
        evidence = []
        warnings.append(f"Destination search unavailable: {type(e).__name__}")
        trace += [event("destination", "tool:web_search", "error", type(e).__name__)]
    trace += [event("destination", "agent:llm", "called")]
    try:
        research = ask_agent("destination", {"destination": q["destination"], "interests": q["interests"], "search_evidence": evidence})
        trace += [event("destination", "agent:llm", "ok")]
    except Exception as e:
        research = "Destination agent unavailable. See search evidence below; details are unverified."
        warnings.append(f"Destination agent failed: {type(e).__name__}")
        trace += [event("destination", "agent:llm", "error", type(e).__name__)]
    return {"search_evidence": evidence, "research": research, "trace": trace + [event("destination", "state", "transition", "destination_complete")], "warnings": warnings, "status": "destination_complete"}

def transport_node(s):
    q = s["request"]
    query = f'{q["origin"]} to {q["destination"]} train bus flight travel options'
    trace = add(s, "transport", "tool:web_search", "called", query)
    warnings = list(s.get("warnings", []))
    try:
        evidence = web_search(query)
        trace += [event("transport", "tool:web_search", "ok", f'{len(evidence)} results')]
    except Exception as e:
        evidence = []
        warnings.append(f"Transport lookup unavailable: {type(e).__name__}")
        trace += [event("transport", "tool:web_search", "error", type(e).__name__)]
    trace += [event("transport", "agent:llm", "called")]
    try:
        answer = ask_agent("transport", {"origin": q["origin"], "destination": q["destination"], "evidence": evidence})
        trace += [event("transport", "agent:llm", "ok")]
    except Exception as e:
        answer = "Transport options unverified. Check official operators directly."
        warnings.append(f"Transport agent failed: {type(e).__name__}")
        trace += [event("transport", "agent:llm", "error", type(e).__name__)]
    return {"transport_evidence": evidence, "transport": answer, "trace": trace + [event("transport", "state", "transition", "transport_complete")], "warnings": warnings, "status": "transport_complete"}

def budget_node(s):
    q = s["request"]
    trace = add(s, "budget", "tool:calculate_budget", "called")
    cost = calculate_budget(q["days"], q["travelers"], q["hotel"], q["food"], q["local"], q["activities"], q["round_trip"])
    cost["within_budget"] = cost["total"] <= q["budget"]
    cost["requested_budget"] = q["budget"]
    trace += [event("budget", "tool:calculate_budget", "ok", f'total={cost["total"]}')]
    warnings = list(s.get("warnings", []))
    trace += [event("budget", "agent:llm", "called")]
    try:
        explanation = ask_agent("budget", {"cost": cost, "days": q["days"], "travelers": q["travelers"]})
        trace += [event("budget", "agent:llm", "ok")]
    except Exception as e:
        explanation = "Budget estimate based only on user-entered assumptions."
        warnings.append(f"Budget agent failed: {type(e).__name__}")
        trace += [event("budget", "agent:llm", "error", type(e).__name__)]
    return {"cost": cost, "budget_summary": explanation, "trace": trace + [event("budget", "state", "transition", "budget_complete")], "warnings": warnings, "status": "budget_complete"}

def itinerary_node(s):
    q = s["request"]
    trace = add(s, "itinerary", "tool:weather_forecast", "called", q["destination"])
    warnings = list(s.get("warnings", []))
    try:
        weather = weather_forecast(q["destination"])
        # Tool returns only weather, never guaranteed to match dates beyond forecast horizon.
        trace += [event("itinerary", "tool:weather_forecast", "ok")]
    except Exception as e:
        weather = {"note": "Weather unavailable; no forecast assumed."}
        warnings.append(f"Weather lookup failed: {type(e).__name__}")
        trace += [event("itinerary", "tool:weather_forecast", "error", type(e).__name__)]
    trace += [event("itinerary", "agent:llm", "called")]
    try:
        itinerary = ask_agent("itinerary", {"request": q, "destination_research": s.get("research"), "transport_research": s.get("transport"), "sources": s.get("search_evidence", []) + s.get("transport_evidence", []), "cost": s["cost"], "budget_notes": s.get("budget_summary"), "weather": weather, "weather_warning": "Forecast is for next 7 days, not necessarily scheduled travel dates; do not attribute it to trip dates unless they match."})
        trace += [event("itinerary", "agent:llm", "ok")]
    except Exception as e:
        itinerary = "Itinerary generation failed; review available research and budget, then retry."
        warnings.append(f"Itinerary agent failed: {type(e).__name__}")
        trace += [event("itinerary", "agent:llm", "error", type(e).__name__)]
    return {"itinerary": itinerary, "weather": weather, "trace": trace + [event("itinerary", "state", "transition", "ready_for_human_review")], "warnings": warnings, "status": "ready_for_human_review"}

def build_graph():
    g = StateGraph(TripState)
    for name, fn in [("destination", destination_node), ("transport", transport_node), ("budget", budget_node), ("itinerary", itinerary_node)]:
        g.add_node(name, fn)
    g.add_edge(START, "destination")
    g.add_edge("destination", "transport")
    g.add_edge("transport", "budget")
    g.add_edge("budget", "itinerary")
    g.add_edge("itinerary", END)
    return g.compile()

def run_trip(request):
    if len(request.get("origin", "").strip()) < 2 or len(request.get("destination", "").strip()) < 2:
        raise ValueError("Origin and destination must have at least two characters")
    if not 1 <= request.get("days", 0) <= 21 or not 1 <= request.get("travelers", 0) <= 20:
        raise ValueError("Days 1-21 and travelers 1-20 required")
    if not 0 <= request.get("budget", -1) <= 100_000_000:
        raise ValueError("Budget must be nonnegative")
    calculate_budget(request["days"], request["travelers"], request["hotel"], request["food"], request["local"], request["activities"], request["round_trip"])  # validate costs before network or LLM
    return build_graph().invoke({"request": request, "trace": [], "warnings": [], "status": "started"})
