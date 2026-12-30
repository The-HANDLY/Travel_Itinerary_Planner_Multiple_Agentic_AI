Note:- The program runs best on python 3.11.x
---------------------------------------------------------------------------------------------------------------------------
Try the deployed version here :- https://travel-itinerary-planner-multiple.onrender.com/
---------------------------------------------------------------------------------------------------------------------------

# AG-05 Multi-Agent AI Travel Itinerary Planner
I built this project to explore how Agentic AI and multi-agent systems work in real-world applications.

The idea was to create an AI-powered travel planner that could handle different parts of trip planning instead of relying on a single AI model to do everything.

For this, I used LangGraph, LangChain, Groq LLMs, and Streamlit to build a system where four specialized AI agents work together to research destinations, explore transportation options, estimate expenses, and generate a personalized travel itinerary.

This project helped me understand how AI agents can use external tools, share information, and complete tasks through a structured workflow.

Features
Multi-Agent System: Four specialized AI agents handle different travel-planning tasks.
Destination Research: Searches for attractions and places to visit.
Transport Research: Explores possible transportation options.
Budget Estimation: Calculates estimated expenses based on user inputs.
Personalized Itinerary: Generates a day-by-day travel plan.
Weather Information: Retrieves weather forecasts using Open-Meteo.
Workflow Tracking: Records agent execution, tool calls, and errors.
Human Approval: Allows users to review and approve the generated draft.
JSON Export: Lets users download workflow execution details.
AI Agents

I divided the travel-planning process into four agents.

1. Destination Research Agent

This agent researches the destination using DDGS web search.

It collects information about:

Tourist attractions
Places to explore
Activities related to user interests

The agent uses search results as evidence instead of relying entirely on the LLM's existing knowledge.

2. Transport Research Agent

This agent researches transportation options between the starting city and destination.

It explores possible travel methods such as:

Trains
Buses
Flights

The goal is to help users understand their transportation options.

The system does not provide confirmed ticket availability or live booking prices.

3. Budget Analysis Agent

This agent helps users understand the estimated cost of their trip.

The calculations include:

Accommodation
Food
Local transportation
Activities
Round-trip transportation

I used a Python calculator for the actual calculations and an LLM to explain the results.

This keeps the numerical calculations separate from AI-generated explanations.

All estimates are based on user-provided assumptions, not real-time prices.

4. Itinerary Planning Agent

This is the final agent in the workflow.

It receives information collected by the previous agents, including:

Destination research
Transportation information
Budget calculations
Weather forecasts

Using this information, it generates a day-by-day travel itinerary based on the user's preferences.

Technologies Used
Technology	Purpose
Python	Backend programming
LangGraph	Multi-agent workflow orchestration
LangChain	LLM integration
Groq	LLM inference
Streamlit	User interface
DDGS	Web search
Open-Meteo API	Weather information
Requests	API communication
Pytest	Testing
How the System Works

The application follows a structured workflow.

The user enters their travel details in the Streamlit interface.
The Destination Agent researches attractions.
The Transport Agent searches for travel options.
The Budget Agent calculates estimated expenses.
The Itinerary Agent combines the collected information.
The application displays the generated travel plan.
The user reviews the draft before approving it.

I used LangGraph shared state to pass information between different agents.

Each agent contributes its output to the workflow state, allowing the next agent to use information generated earlier.

The workflow also records tool calls, errors, and state transitions to make debugging easier.

Project Structure
Multi-Agent-AI-Travel-Planner/
│
├── app.py
├── agents.py
├── config.py
├── workflow.py
├── tools.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
│
└── evaluation/
    └── test_scenarios.py
File Descriptions
app.py: Streamlit interface for entering travel details and displaying results.
agents.py: Contains instructions and logic for the four AI agents.
config.py: Configures the Groq language model.
workflow.py: Manages agent execution using LangGraph.
tools.py: Contains web search, weather, and budget calculation functions.
requirements.txt: Lists Python dependencies.
evaluation/test_scenarios.py: Contains automated workflow tests.
Installation and Setup
1. Clone the Repository
git clone https://github.com/YOUR_USERNAME/Multi-Agent-AI-Travel-Planner.git
cd Multi-Agent-AI-Travel-Planner

Replace YOUR_USERNAME with your GitHub username.

2. Create a Virtual Environment

I recommend Python 3.11 for this project.

Windows:

py -3.11 -m venv .venv

Activate:

.\.venv\Scripts\Activate.ps1

Linux / GitHub Codespaces:

python3.11 -m venv .venv
source .venv/bin/activate
3. Install Dependencies
python -m pip install -r requirements.txt
4. Configure Groq API Key

Create a .env file in the project directory.

Add:

GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile

Replace your_groq_api_key with your actual API key.

The Groq model must also be available to your account.

Never upload your .env file or API key to GitHub.

5. Run the Application
python -m streamlit run app.py

Open the local URL displayed in the terminal, usually:

http://localhost:8501

Testing and Evaluation

I included automated tests to check whether the workflow behaves as expected.

The evaluation contains 10 representative travel scenarios, along with additional checks for invalid inputs and failures.

The tests cover:

Successful workflow execution
Agent state transitions
Tool-call logging
Budget calculations
Low-budget scenarios
Search failures
Invalid user inputs

To run the tests:

python -m pytest -q evaluation

These tests use mocked responses for web search, weather, and LLM calls.

This means they test the application's workflow logic, not the accuracy of live travel information or external APIs.

Challenges and Learning

While working on this project, I explored several concepts that helped me understand Agentic AI better.

1. Multi-Agent Architecture

I learned how to divide a complex task into smaller responsibilities handled by different AI agents.

2. LangGraph and Shared State

I explored how LangGraph manages execution and passes information between agents.

3. Tool Integration

I learned how AI systems can use external tools to retrieve information instead of depending entirely on language models.

4. Error Handling

External APIs and AI models can fail, so I added error handling and warnings to make the workflow more reliable.

5. Testing Agentic Systems

I explored how mocked responses can be used to test workflow execution without repeatedly calling external APIs.

Limitations

This project is a learning-focused implementation and is not intended to replace verified travel-booking services.

Some limitations include:

Transportation prices and availability are not verified in real time.
Budget estimates depend on user-entered assumptions.
Weather forecasts cover a limited period and may not correspond to the selected travel dates.
Web search results may contain outdated or incomplete information.
External APIs and LLM requests may occasionally fail.
Human approval applies only to the generated draft.
The application does not perform bookings, payments, or reservations.
Future Improvements

Some improvements I would like to explore include:

Adding conditional agent routing using LangGraph.
Allowing agents to revise their outputs based on feedback.
Improving budget optimization.
Adding more reliable travel information sources.
Implementing itinerary quality evaluation.
Improving the Streamlit interface.
Deploying the application for easier access.
References
LangGraph Documentation
LangChain Groq Integration
DDGS
Open-Meteo Weather API
Open-Meteo Geocoding API
Final Thoughts

This project gave me practical experience with building a multi-agent AI application.

My main goal was not just to generate travel itineraries, but to understand how multiple AI agents can work together, interact with tools, share information, and complete a larger task.

I plan to continue improving the project as I learn more about Agentic AI, LangGraph, and autonomous systems.
