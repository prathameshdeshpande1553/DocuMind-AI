from typing import TypedDict, List

from groq import Groq
from langgraph.graph import StateGraph, START, END

from backend.config import GROQ_API_KEY, GROQ_MODEL

from backend.rag.embeddings import create_embeddings
from backend.rag.vector_store import get_collection
from backend.rag.llm import generate_answer


# ---------------- GROQ CLIENT ----------------

client = Groq(api_key=GROQ_API_KEY)


# ---------------- AGENT STATE ----------------

class AgentState(TypedDict):

    question: str
    context: str
    documents: List
    metadatas: List
    relevant_documents: List
    sources: List
    answer: str


# ---------------- NODE 1: RETRIEVE DOCUMENTS ----------------

def retrieve_documents(state: AgentState):

    question = state["question"]

    question_embedding = create_embeddings([question])

    collection = get_collection()

    results = collection.query(
        query_embeddings=question_embedding.tolist(),
        n_results=5
    )

    documents = results["documents"][0] or []
    metadatas = results["metadatas"][0] or []

    return {
        "documents": documents,
        "metadatas": metadatas
    }


# ---------------- NODE 2: GRADE DOCUMENT RELEVANCE ----------------

def grade_documents(state: AgentState):

    question = state["question"]

    relevant_documents = []

    for document in state["documents"]:

        prompt = f"""
        You are a document relevance evaluator.

        Check whether the document contains information
        that can help answer the user's question.

        User Question:
        {question}

        Document:
        {document}

        Respond with ONLY one word:
        YES or NO.

        YES means relevant.
        NO means irrelevant.
        """

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0
        )

        decision = response.choices[0].message.content.strip().upper()

        decision = decision.split()[0].strip(".,:;!?") if decision else ""

        print("Relevance Grader Decision:", decision)

        if decision == "YES":

            relevant_documents.append(document)

    context = "\n\n".join(relevant_documents)

    return {
        "relevant_documents": relevant_documents,
        "context": context
    }


# ---------------- CONDITIONAL ROUTING ----------------

def check_relevance(state: AgentState):

    if state["relevant_documents"]:
        return "generate"

    return "fallback"


# ---------------- NODE 3: GENERATE ANSWER ----------------

def generate_response(state: AgentState):

    answer = generate_answer(
        question=state["question"],
        context=state["context"]
    )

    return {
        "answer": answer
    }


# ---------------- NODE 4: FALLBACK RESPONSE ----------------

def fallback_response(state: AgentState):

    return {
        "answer": (
            "The information was not found "
            "in the uploaded documents."
        )
    }


# ---------------- NODE 5: PREPARE SOURCES ----------------

def prepare_sources(state: AgentState):

    relevant_documents = state["relevant_documents"]
    metadatas = state["metadatas"]

    sources = []

    for document, metadata in zip(
        state["documents"],
        metadatas
    ):

        if document in relevant_documents and metadata:

            source_info = {
                "document": metadata.get("source", "Unknown"),
                "page": metadata.get("page", "Unknown")
            }

            if source_info not in sources:
                sources.append(source_info)

    return {
        "sources": sources
    }


# ---------------- BUILD LANGGRAPH ----------------

workflow = StateGraph(AgentState)

workflow.add_node("retrieve", retrieve_documents)
workflow.add_node("grade", grade_documents)
workflow.add_node("generate", generate_response)
workflow.add_node("fallback", fallback_response)
workflow.add_node("sources", prepare_sources)

workflow.add_edge(START, "retrieve")

workflow.add_edge("retrieve", "grade")

workflow.add_conditional_edges(
    "grade",
    check_relevance,
    {
        "generate": "generate",
        "fallback": "fallback"
    }
)

workflow.add_edge("generate", "sources")
workflow.add_edge("fallback", "sources")

workflow.add_edge("sources", END)

agent_graph = workflow.compile()


# ---------------- RUN AGENT ----------------

def run_agent(question):

    result = agent_graph.invoke({

        "question": question,
        "context": "",
        "documents": [],
        "metadatas": [],
        "relevant_documents": [],
        "sources": [],
        "answer": ""

    })

    return {
        "question": question,
        "answer": result["answer"],
        "sources": result["sources"]
    }