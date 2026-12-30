"""10 representative MOCKED scenarios. No live sources or LLM claims."""
import pytest
import workflow

SCENARIOS = [
 ("Patna", "Manali", 5, 2, 20000),
 ("Delhi", "Jaipur", 2, 1, 10000),
 ("Mumbai", "Goa", 4, 3, 50000),
 ("Chennai", "Ooty", 3, 2, 15000),
 ("Kolkata", "Darjeeling", 6, 1, 30000),
 ("Bengaluru", "Mysuru", 1, 4, 12000),
 ("Hyderabad", "Hampi", 3, 2, 1000), # over budget
 ("Delhi", "Agra", 2, 2, 0), # zero budget
 ("Pune", "Lonavala", 2, 1, 8000),
 ("Lucknow", "Varanasi", 4, 2, 25000),
]

def make_request(row):
    origin, destination, days, travelers, budget = row
    return {"origin": origin, "destination": destination, "days": days, "travelers": travelers, "budget": budget, "interests": "sightseeing", "hotel": 1000.0, "food": 300.0, "local": 200.0, "activities": 100.0, "round_trip": 2000.0}

@pytest.mark.parametrize("scenario", SCENARIOS)
def test_mocked_trip_scenarios(monkeypatch, scenario):
    monkeypatch.setattr(workflow, "web_search", lambda query: [{"title": "Mock example", "url": "https://example.org", "snippet": "Mock evidence; not factual travel data"}])
    monkeypatch.setattr(workflow, "weather_forecast", lambda city: {"note": "MOCK forecast only"})
    monkeypatch.setattr(workflow, "ask_agent", lambda role, context: f"MOCK {role} output (not actual travel advice)")
    result = workflow.run_trip(make_request(scenario))
    assert result["status"] == "ready_for_human_review"
    assert result["cost"]["total"] >= 0
    assert any(x["node"] == "budget" for x in result["trace"])
    assert any(x["event"] == "tool:web_search" and x["status"] == "ok" for x in result["trace"])
    assert any(x["event"] == "tool:weather_forecast" and x["status"] == "ok" for x in result["trace"])
    assert len(result["trace"]) >= 12


def test_search_failure_is_logged(monkeypatch):
    def broken(_):
        raise ConnectionError("mock connection failure")
    monkeypatch.setattr(workflow, "web_search", broken)
    monkeypatch.setattr(workflow, "weather_forecast", lambda _: {"note": "MOCK"})
    monkeypatch.setattr(workflow, "ask_agent", lambda role, context: "MOCK")
    result = workflow.run_trip(make_request(SCENARIOS[0]))
    assert any(t["status"] == "error" and t["event"] == "tool:web_search" for t in result["trace"])
    assert result["warnings"]

@pytest.mark.parametrize("changes", [{"days": 0}, {"travelers": 0}, {"budget": -1}, {"origin": ""}, {"hotel": -10}])
def test_invalid_input(changes):
    q = make_request(SCENARIOS[0]); q.update(changes)
    with pytest.raises(ValueError):
        workflow.run_trip(q)
