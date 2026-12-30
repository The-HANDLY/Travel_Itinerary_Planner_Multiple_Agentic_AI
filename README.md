# AG-05 Multi-Agent AI Travel Itinerary Planner

**Internship MVP.** Four distinct model-driven roles, three tools, LangGraph shared state, traces, fault handling, human draft approval, and ten mocked evaluation scenarios.

## What it does
- Destination research agent calls a real web-search tool (DDGS).
- Transport research agent separately researches transport options using search.
- Budget analyst uses a deterministic calculator on **user-editable assumptions**; does not claim live prices.
- Itinerary agent joins the research, numerical budget, and real Open-Meteo forecast, then prepares a draft.
- Each step logs start, results/failure, and an explicit state transition. The UI shows tool-call traces and allows JSON evidence export.
- Approval is for the *draft only*. No booking, purchase, external messages, or payments are implemented.

**Important:** A weather forecast only covers a limited horizon; the application prompts the LLM not to attribute today's short-range forecast to distant trip dates. Search excerpts can be incomplete or wrong. Do not use generated plans as confirmed availability or travel permission.

## Windows setup (PowerShell, VS Code)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```
Edit `.env` and replace `replace_with_your_key` with a **real** GROQ_API_KEY from your own account. Select `.venv` as VS Code Python interpreter. If PowerShell activation is blocked, use `.\.venv\Scripts\python.exe` directly for commands.

```powershell
python -m streamlit run app.py
```

## Testing
```powershell
python -m pytest -q evaluation
```
10 representative scenarios test state transitions, tool traces, happy paths, budget extremes, plus extra failures/invalid input checks. **They use mocked web/weather/LLM responses**, not real-world travel validation. Commit actual evaluation output after running the command, without secrets or private data. To assess live reliability, run documented manual tests with legitimate APIs. Never claim mock-based success proves live API accuracy.

## Workflow state
`request` -> `research`/`search_evidence` -> `transport`/`transport_evidence` -> `cost`/`budget_summary` -> `weather`/`itinerary` -> `ready_for_human_review`. Each node adds trace entries and captures nonfatal network/model errors. Insufficient tools become warnings rather than invented data.

## Sources and limitations
- LangGraph graph/state API: https://docs.langchain.com/oss/python/langgraph/graph-api
- LangChain Groq integration: https://docs.langchain.com/oss/python/integrations/chat/groq
- DDGS search library: https://github.com/deedy5/ddgs
- Open-Meteo forecast: https://open-meteo.com/en/docs
- Open-Meteo geocoding: https://open-meteo.com/en/docs/geocoding-api
- External sites found through web search must be attributed in generated answers; do not present excerpts as verified official data.
- API/network dependencies may fail or change. Groq model availability depends on the user's account; edit `GROQ_MODEL` accordingly.
- `requirements.txt` uses bounded dependency versions to constrain compatibility; record exact resolved versions with `python -m pip freeze` after installation for strict reproducibility. No APIs or keys are included in this repository.
- Forecast endpoint is attempted for the destination; its 7-day results might not align with user dates, so it must not be presented as trip-date evidence.
- Budget is INR and uses user assumptions: hotel nights = days - 1, shared hotel and local expenses, per-person food and activities, entire group's return transport. It excludes unspecified expenses. This is **not** a booking quote.

## Demonstration checklist
1. Run app and enter origin, destination, days, travelers, interests and budget assumptions.
2. Generate itinerary; inspect budget component math.
3. Inspect destination and transport queries/agent outputs.
4. View trace table; demonstrate weather search, tool failures, and state transitions.
5. Approve draft locally, show no external booking action takes place.
6. Run tests with `python -m pytest -q evaluation` and report the **actual** results.

## Academic integrity
Develop, test, and explain each module yourself before submission. Do not commit `.env`, personal trip details, fake prices or fabricated test output. This starter is an implementation to adapt and validate, not verified production software.
