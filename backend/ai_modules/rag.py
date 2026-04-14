"""RAG module: FAISS retrieval + Groq question generation with safe fallbacks."""
import json
import pickle
import re
from pathlib import Path
from typing import List, Optional

import faiss
from fastapi import HTTPException
from sentence_transformers import SentenceTransformer

BACKEND_DIR = Path(__file__).resolve().parent.parent
VECTOR_STORE_DIR = BACKEND_DIR / "vector_store"
MODEL_NAME = "all-MiniLM-L6-v2"

_embedding_model: Optional[SentenceTransformer] = None
MAX_CANDIDATES = 20


def _get_embedding_model() -> SentenceTransformer:
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = SentenceTransformer(MODEL_NAME)
    return _embedding_model


def chunk_text(text: str, chunk_size: int = 300) -> List[str]:
    if not text or not text.strip():
        return []
    words = text.split()
    return [
        " ".join(words[i:i + chunk_size])
        for i in range(0, len(words), chunk_size)
        if " ".join(words[i:i + chunk_size]).strip()
    ]


def create_faiss_index(resume_id: int, chunks: List[str]) -> None:
    if not chunks:
        return
    VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)
    model = _get_embedding_model()
    embeddings = model.encode(chunks, show_progress_bar=False)

    index = faiss.IndexFlatL2(embeddings.shape[1])
    index.add(embeddings.astype("float32"))

    faiss.write_index(index, str(VECTOR_STORE_DIR / f"{resume_id}.index"))
    with open(VECTOR_STORE_DIR / f"{resume_id}_chunks.pkl", "wb") as f:
        pickle.dump(chunks, f)


def index_exists(resume_id: int) -> bool:
    return (VECTOR_STORE_DIR / f"{resume_id}.index").exists()


def retrieve_context(resume_id: int, query: str, top_k: int = 5) -> List[str]:
    index_path = VECTOR_STORE_DIR / f"{resume_id}.index"
    chunks_path = VECTOR_STORE_DIR / f"{resume_id}_chunks.pkl"

    if not index_path.exists() or not chunks_path.exists():
        return []

    try:
        index = faiss.read_index(str(index_path))
        with open(chunks_path, "rb") as f:
            chunks = pickle.load(f)
    except Exception:
        raise HTTPException(status_code=500, detail="Vector index corrupted")

    model = _get_embedding_model()
    query_emb = model.encode([query], show_progress_bar=False).astype("float32")
    k = min(top_k, len(chunks))
    _, indices = index.search(query_emb, k)
    return [chunks[i] for i in indices[0] if 0 <= i < len(chunks)]


DEFAULT_QUESTION_BANK = {
    1: [
        {"question_text": "Explain one core concept from your background that you use most often.", "question_type": "technical", "difficulty_level": 1},
        {"question_text": "Walk me through a simple project task you handled end to end.", "question_type": "project", "difficulty_level": 1},
        {"question_text": "How do you approach debugging when a feature does not work?", "question_type": "technical", "difficulty_level": 1},
        {"question_text": "Tell me about a time you collaborated with a teammate to solve a problem.", "question_type": "behavioral", "difficulty_level": 1},
    ],
    2: [
        {"question_text": "How would you design a reliable solution for one requirement from this role?", "question_type": "technical", "difficulty_level": 2},
        {"question_text": "Describe a project tradeoff you made and why it was the right choice.", "question_type": "project", "difficulty_level": 2},
        {"question_text": "How do you ensure quality when delivering under a deadline?", "question_type": "behavioral", "difficulty_level": 2},
        {"question_text": "What improvements would you make to one of your past projects now?", "question_type": "project", "difficulty_level": 2},
    ],
    3: [
        {"question_text": "Design a scalable approach for a complex requirement in this role.", "question_type": "technical", "difficulty_level": 3},
        {"question_text": "Explain a difficult technical decision you made and defend alternatives.", "question_type": "technical", "difficulty_level": 3},
        {"question_text": "Describe how you would mentor others while delivering a high-stakes project.", "question_type": "behavioral", "difficulty_level": 3},
        {"question_text": "How would you evaluate and improve system reliability in production?", "question_type": "technical", "difficulty_level": 3},
    ],
}


def get_default_questions(difficulty_level: int = 2, limit: int = 10) -> List[dict]:
    ordered = DEFAULT_QUESTION_BANK.get(difficulty_level, []) + DEFAULT_QUESTION_BANK.get(2, []) + DEFAULT_QUESTION_BANK.get(1, [])
    deduped = []
    seen = set()
    for q in ordered:
        key = q["question_text"].strip().lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(dict(q))
        if len(deduped) >= limit:
            break
    return deduped


def generate_questions(
    resume_id: int,
    job_role: str,
    difficulty_level: int = 2,
    limit: int = 10,
    max_candidates: int = MAX_CANDIDATES,
) -> List[dict]:
    """Generate interview questions and return normalized question objects.

    Returned schema (backward-compatible):
    - question_text, question, question_type, type, difficulty_level
    """
    print(f"\n[RESUME {resume_id}] Generating personalized questions for role: {job_role}")
    
    context_chunks = retrieve_context(
        resume_id,
        "Generate interview questions based on skills, projects, experience, and gaps",
        top_k=5,
    )
    context = "\n\n".join(context_chunks) if context_chunks else "No resume context available."
    
    print(f"[RESUME {resume_id}] Context retrieved: {len(context_chunks)} chunks, {len(context)} chars")
    if context_chunks:
        print(f"[RESUME {resume_id}] Sample context: {context[:200]}...")

        prompt = f"""You are an expert technical interviewer for the role of {job_role}.

CRITICAL: Generate questions ONLY based on this candidate's actual resume and job description below.
Generate questions at difficulty level {difficulty_level} (1 easy, 2 medium, 3 hard).
Prefer new variations based on resume. Avoid exact duplicates but you may revisit similar topics.
Do not repeat exact wording unless intentionally revisiting a concept.

Candidate's Resume & Job Description:
{context}

Generate exactly {max_candidates} interview questions that:
1. Are specific to THIS CANDIDATE's background and the {job_role} role
2. Reference skills, projects, or experiences mentioned in their resume
3. Address gaps between resume and job requirements
4. Are technical, behavioral, or project-based
5. Include difficulty_level for each question

Return ONLY valid JSON array — no markdown, no explanation:
[
    {{"question_text": "Based on your [specific tech/project from resume], how would you approach [JD requirement]?", "question_type": "technical", "difficulty_level": {difficulty_level}}},
    {{"question_text": "Tell me about your experience with [specific skill from resume]...", "question_type": "technical", "difficulty_level": {difficulty_level}}}
]

question_type must be one of: technical | behavioral | project

IMPORTANT: Every question must be SPECIFIC to this resume and JD. NO generic questions!"""

    try:
        from services.ai_service import groq_chat
        raw = groq_chat(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=1500,
        )
        # Clean any markdown wrapping
        raw = re.sub(r"```json|```", "", raw).strip()
        # Find the JSON array
        start = raw.find("[")
        end = raw.rfind("]")
        if start == -1 or end == -1:
            raise ValueError("No JSON array found in response")
        questions = json.loads(raw[start:end + 1])

        # Validate and normalize
        validated = []
        for q in questions:
            if not isinstance(q, dict):
                continue
            question_text = str(q.get("question_text") or q.get("question") or "").strip()
            if not question_text:
                continue
            q_type = str(q.get("question_type") or q.get("type") or "technical").strip().lower()
            if q_type not in {"technical", "behavioral", "project"}:
                q_type = "technical"
            try:
                q_diff = int(q.get("difficulty_level", difficulty_level))
            except Exception:
                q_diff = difficulty_level
            q_diff = max(1, min(3, q_diff))
            validated.append({
                "question_text": question_text,
                "question": question_text,
                "question_type": q_type,
                "type": q_type,
                "difficulty_level": q_diff,
            })
        if len(validated) >= 5:
            result = validated[: min(limit, max_candidates)]
            print(f"[RESUME {resume_id}] ✓ Successfully generated {len(result)} personalized questions via Groq")
            return result
        raise ValueError(f"Only {len(validated)} valid questions returned")

    except Exception as e:
        import traceback
        print(f"\n[RESUME {resume_id}] ✗ Groq API FAILED - using fallback generic questions")
        print(f"[RESUME {resume_id}] Error: {e}")
        print(f"[RESUME {resume_id}] Traceback:\n{traceback.format_exc()}")
        print(f"[RESUME {resume_id}] Your questions WILL NOT be personalized. Check Groq API key and status.")
        fallback = get_default_questions(difficulty_level=difficulty_level, limit=limit)
        return [
            {
                **q,
                "question": q["question_text"],
                "type": q["question_type"],
            }
            for q in fallback
        ]
