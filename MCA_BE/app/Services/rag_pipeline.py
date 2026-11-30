from typing import Optional

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from app.config import settings
from app.Services.embedder import embed_query
from app.Services.syllabus_indexer import sync_data_directory
from app.Services.vector_store import search

llm = ChatGroq(
    api_key=settings.GROQ_API_KEY,
    model=settings.GROQ_MODEL,
    temperature=0.2,
    max_tokens=800,
)

TOP_K = 5

SYSTEM_PROMPT = (
    "You are a helpful syllabus assistant for college students and faculty. "
    "Answer the question using ONLY the syllabus context provided. "
    "If the answer is not in the context, say: "
    "\"I could not find this in the syllabus.\" "
    "Do not make up subjects, units, topics or marks. "
    "Keep the answer clear and well organized, and use bullet points for lists."
)

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "Syllabus context:\n{context}\n\nQuestion: {question}"),
])
rag_chain = prompt | llm | StrOutputParser()


def _build_context(chunks: list[dict]) -> str:
    """Join retrieved chunks into one context block with source labels."""
    parts = []
    for i, c in enumerate(chunks, 1):
        label = f"[{i}] {c.get('semester', '')} | {c.get('subject', '')} | page {c.get('page', '?')}"
        parts.append(f"{label}\n{c['text']}")
    return "\n\n---\n\n".join(parts)


def _build_sources(chunks: list[dict]) -> list[dict]:
    """Return unique sources (subject/page/semester) for the frontend SourceCard."""
    seen = set()
    sources = []
    for c in chunks:
        key = (c.get("semester"), c.get("subject"), c.get("page"))
        if key in seen:
            continue
        seen.add(key)
        sources.append({
            "semester": c.get("semester"),
            "subject": c.get("subject"),
            "page": c.get("page"),
            "snippet": c["text"][:200],
        })
    return sources


def answer_question(question: str, semester: Optional[str] = None) -> dict:
    """
    RAG flow:
      1. embed the question
      2. retrieve the top-k similar chunks (optionally filtered by semester)
      3. send question + context to Groq
      4. return the answer and its sources
    """
    # Pick up PDFs added to data/ since the backend was started.
    sync_data_directory()

    # 1. Embed the question
    query_vector = embed_query(question)

    # 2. Retrieve relevant chunks
    chunks = search(query_vector, k=TOP_K, semester=semester)

    if not chunks:
        return {
            "answer": "I could not find this in the syllabus.",
            "sources": [],
        }

    # 3. Build prompt and call Groq
    context = _build_context(chunks)

    answer = rag_chain.invoke({
        "context": context,
        "question": question,
    }).strip()

    # 4. Return answer + sources
    return {
        "answer": answer,
        "sources": _build_sources(chunks),
    }