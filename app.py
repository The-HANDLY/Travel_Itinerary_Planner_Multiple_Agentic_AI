import json
import streamlit as st
from workflow import run_trip

st.set_page_config(page_title="AG-05 | Travel Planner", layout="wide")
st.title("AG-05 | Multi-Agent Travel Itinerary Planner")
st.caption("Research and illustrative budget only. No live ticket prices, bookings, or payments.")
with st.form("trip"):
    a, b = st.columns(2)
    with a:
        origin = st.text_input("Starting city", "Patna")
        destination = st.text_input("Destination", "Manali")
        days = st.number_input("Days", min_value=1, max_value=21, value=5, step=1)
        travelers = st.number_input("Travelers", min_value=1, max_value=20, value=2, step=1)
    with b:
        budget = st.number_input("Total budget (INR)", min_value=0.0, value=20000.0, step=500.0)
        interests = st.text_input("Interests", "nature, sightseeing")
        st.caption("All costs below are YOUR illustrative assumptions, not verified prices.")
        hotel = st.number_input("Shared hotel cost per night (INR)", min_value=0.0, value=1800.0, step=100.0)
        food = st.number_input("Food per traveler/day (INR)", min_value=0.0, value=500.0, step=50.0)
        local = st.number_input("Local transport total/day (INR)", min_value=0.0, value=500.0, step=50.0)
        activities = st.number_input("Activities per traveler/day (INR)", min_value=0.0, value=300.0, step=50.0)
        round_trip = st.number_input("Round-trip intercity transport for ALL travelers (INR)", min_value=0.0, value=5000.0, step=500.0)
    submitted = st.form_submit_button("Research and draft itinerary", type="primary")
if submitted:
    request = {"origin": origin.strip(), "destination": destination.strip(), "days": int(days), "travelers": int(travelers), "budget": float(budget), "interests": interests[:250], "hotel": float(hotel), "food": float(food), "local": float(local), "activities": float(activities), "round_trip": float(round_trip)}
    try:
        with st.spinner("Running four agents and tools..."):
            st.session_state["trip_result"] = run_trip(request)
            st.session_state["approved"] = False
    except Exception as exc:
        st.error(f"The workflow could not start: {type(exc).__name__}: {exc}")
result = st.session_state.get("trip_result")
if result:
    cost = result["cost"]
    st.subheader("Budget estimate")
    c1, c2 = st.columns(2)
    c1.metric("Estimated total (INR)", f'₹{cost["total"]:,.0f}')
    c2.metric("Budget status", "Within entered budget" if cost["within_budget"] else "Over entered budget")
    st.caption(cost["basis"] + ". " + cost["excludes"])
    st.json(cost["components"])
    st.subheader("Draft itinerary")
    st.markdown(result["itinerary"])
    with st.expander("Destination research"):
        st.markdown(result.get("research", ""))
    with st.expander("Transport research"):
        st.markdown(result.get("transport", ""))
    with st.expander("Budget agent review"):
        st.markdown(result.get("budget_summary", ""))
    if result.get("warnings"):
        st.warning("Some steps failed or had limited evidence: " + "; ".join(result["warnings"]))
    st.subheader("Human review")
    st.info("The approval below approves a DRAFT only. This application does not book, purchase, message vendors, or make consequential external actions.")
    st.checkbox("I reviewed this draft and approve it for personal use", key="approved")
    if st.session_state["approved"]:
        st.success("Draft approved locally. No external action taken.")
    st.subheader("Workflow state and tool-call logs")
    st.write("Current state:", result.get("status"))
    st.dataframe(result.get("trace", []), use_container_width=True)
    st.download_button("Download run evidence (JSON)", data=json.dumps({"status": result.get("status"), "trace": result.get("trace"), "warnings": result.get("warnings"), "budget": cost}, indent=2), file_name="trip_run_evidence.json", mime="application/json")
