\# Lead Qualification Agent — LangGraph + Claude API



Agente de calificación de leads construido con LangGraph y Claude API.



\## Stack

\- LangGraph — orquestación del grafo

\- Claude Haiku — LLM node para scoring

\- Python 3.14



\## Arquitectura

StateGraph con 4 nodos y conditional edge que routea leads a HOT / WARM / COLD según score 0-100.



\## Setup

1\. Clonar el repo

2\. Crear venv: `python -m venv venv`

3\. Activar: `venv\\Scripts\\activate`

4\. Instalar: `pip install langgraph langchain-anthropic python-dotenv`

5\. Crear `.env` con `ANTHROPIC\_API\_KEY=tu-key`

6\. Ejecutar: `python agent.py`

