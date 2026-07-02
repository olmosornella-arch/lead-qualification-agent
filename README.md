# Lead Qualification Agent — LangGraph + Claude API

An AI-powered lead qualification agent built with LangGraph and Claude API.

## Stack

- LangGraph — graph orchestration
- Claude Haiku — LLM node for lead scoring
- Python 3.14

## Architecture

StateGraph with 4 nodes and a conditional edge that routes leads to HOT / WARM / COLD based on a 0-100 score assigned by Claude.

Nodes: ingest_lead -> enrich_data -> score_lead -> route_by_score -> assign_hot / assign_warm / assign_cold -> END

## Setup

1. Clone the repo
2. Create venv: python -m venv venv
3. Activate: venv\Scripts\activate
4. Install: pip install langgraph langchain-anthropic python-dotenv
5. Create .env with ANTHROPIC_API_KEY=your-key-here
6. Run: python agent.py

## Built by

Ornella Olmos — AI Operations and Automation Engineer