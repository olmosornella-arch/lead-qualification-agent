# ============================================================
# Lead Qualification Agent — LangGraph + Claude API
# Ornella Olmos — Portfolio Project
# ============================================================

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
from langchain_anthropic import ChatAnthropic
from dotenv import load_dotenv

load_dotenv()

# ─────────────────────────────────────────
# STATE — diccionario que viaja por todo el grafo
# ─────────────────────────────────────────
class LeadState(TypedDict):
    name: str
    company: str
    role: str
    company_size: str
    source: str
    crm_data: str
    score: int
    classification: str
    next_action: str

# ─────────────────────────────────────────
# LLM — Claude Haiku (rápido y económico)
# ─────────────────────────────────────────
llm = ChatAnthropic(model="claude-haiku-4-5-20251001", temperature=0)

# ─────────────────────────────────────────
# NODO 1: ingest_lead
# ─────────────────────────────────────────
def ingest_lead(state: LeadState) -> LeadState:
    print(f"\n[NODO 1] ingest_lead")
    print(f"  → Recibiendo: {state['name']} | {state['role']} en {state['company']}")
    return state

# ─────────────────────────────────────────
# NODO 2: enrich_data (simula tool call al CRM)
# En producción: query a Supabase / Apollo.io
# ─────────────────────────────────────────
def enrich_data(state: LeadState) -> LeadState:
    print(f"\n[NODO 2] enrich_data")
    print(f"  → Tool call: CRM.search('{state['company']}')")

    crm_response = f"""
    Empresa: {state['company']}
    Tamaño: {state['company_size']}
    Industria: SaaS / Tech
    Deals anteriores: 0
    Fuente original: {state['source']}
    """

    print(f"  → CRM response recibida ✓")
    return {**state, "crm_data": crm_response}

# ─────────────────────────────────────────
# NODO 3: score_lead (LLM node — Claude)
# ─────────────────────────────────────────
def score_lead(state: LeadState) -> LeadState:
    print(f"\n[NODO 3] score_lead — Claude evaluando...")

    prompt = f"""Eres un experto en calificación de leads B2B para una empresa de software.

Analizá este lead y asigná un score del 0 al 100 basándote en estos criterios:
- Cargo: CEO/Founder=+30, VP/Director=+20, Manager=+10, Junior=-5
- Tamaño: enterprise(500+)=+25, mid(50-500)=+15, small(10-50)=+5, startup=-5
- Fuente: referral=+15, inbound=+5, cold=-5

Datos del lead:
- Nombre: {state['name']}
- Empresa: {state['company']}
- Cargo: {state['role']}
- Tamaño empresa: {state['company_size']}
- Fuente: {state['source']}
- Data CRM: {state['crm_data']}

Respondé ÚNICAMENTE con un número entero entre 0 y 100. Sin texto, sin explicación."""

    response = llm.invoke(prompt)
    score = int(response.content.strip())

    print(f"  → Score asignado por Claude: {score}/100")
    return {**state, "score": score}

# ─────────────────────────────────────────
# CONDITIONAL EDGE — el rombo del diagrama
# ─────────────────────────────────────────
def route_by_score(state: LeadState) -> Literal["assign_hot", "assign_warm", "assign_cold"]:
    score = state["score"]
    print(f"\n[CONDITIONAL EDGE] route_by_score")
    print(f"  → Score {score} → ", end="")

    if score >= 70:
        print("PATH: assign_hot 🔥")
        return "assign_hot"
    elif score >= 40:
        print("PATH: assign_warm 🌡")
        return "assign_warm"
    else:
        print("PATH: assign_cold ❄️")
        return "assign_cold"

# ─────────────────────────────────────────
# NODOS DE OUTCOME
# ─────────────────────────────────────────
def assign_hot(state: LeadState) -> LeadState:
    print(f"\n[NODO 4] assign_hot")
    return {
        **state,
        "classification": "HOT",
        "next_action": "Llamada inmediata — agendar demo en las próximas 2 horas"
    }

def assign_warm(state: LeadState) -> LeadState:
    print(f"\n[NODO 4] assign_warm")
    return {
        **state,
        "classification": "WARM",
        "next_action": "Enrollar en Apollo sequence — nurture de 5 emails"
    }

def assign_cold(state: LeadState) -> LeadState:
    print(f"\n[NODO 4] assign_cold")
    return {
        **state,
        "classification": "COLD",
        "next_action": "Archivar en CRM con tag cold-2026"
    }

# ─────────────────────────────────────────
# CONSTRUIR EL GRAFO
# ─────────────────────────────────────────
def build_graph():
    graph = StateGraph(LeadState)

    # Nodos
    graph.add_node("ingest_lead", ingest_lead)
    graph.add_node("enrich_data", enrich_data)
    graph.add_node("score_lead", score_lead)
    graph.add_node("assign_hot", assign_hot)
    graph.add_node("assign_warm", assign_warm)
    graph.add_node("assign_cold", assign_cold)

    # Edges lineales
    graph.set_entry_point("ingest_lead")
    graph.add_edge("ingest_lead", "enrich_data")
    graph.add_edge("enrich_data", "score_lead")

    # Conditional edge
    graph.add_conditional_edges(
        "score_lead",
        route_by_score,
        {
            "assign_hot": "assign_hot",
            "assign_warm": "assign_warm",
            "assign_cold": "assign_cold"
        }
    )

    # Todos los outcomes van al END
    graph.add_edge("assign_hot", END)
    graph.add_edge("assign_warm", END)
    graph.add_edge("assign_cold", END)

    return graph.compile()

# ─────────────────────────────────────────
# EJECUTAR
# ─────────────────────────────────────────
if __name__ == "__main__":
    agent = build_graph()

    lead = {
        "name": "Carlos Medina",
        "company": "TechCorp SRL",
        "role": "CEO",
        "company_size": "mid",
        "source": "referral",
        "crm_data": "",
        "score": 0,
        "classification": "",
        "next_action": ""
    }

    print("=" * 50)
    print("LEAD QUALIFICATION AGENT — LangGraph + Claude")
    print("=" * 50)

    result = agent.invoke(lead)

    print("\n" + "=" * 50)
    print("RESULTADO FINAL")
    print("=" * 50)
    print(f"Lead:          {result['name']}")
    print(f"Empresa:       {result['company']}")
    print(f"Score:         {result['score']}/100")
    print(f"Clasificación: {result['classification']}")
    print(f"Próximo paso:  {result['next_action']}")