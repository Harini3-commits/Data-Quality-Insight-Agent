from typing import Optional

from fastapi import APIRouter, Query

from app.services.rag_service import RAGService

router = APIRouter(prefix="/api/rag", tags=["RAG"])


@router.get("/query")
def rag_query(
    question: str = Query(..., description="Question en langage naturel"),
    scope: Optional[str] = Query(
        None,
        description="Filtre: 'lidl', 'burger-king', 'auto-ecole' ou None pour tous",
    ),
    top_k: int = Query(3, ge=1, le=10, description="Nombre max de documents à récupérer"),
):
    """
    Endpoint RAG :
    - Recherche dans la base ChromaDB les documents les plus pertinents
    - Appelle Ollama pour générer une réponse augmentée par ce contexte
    """
    result = RAGService.generate_rag_answer(question=question, scope=scope, top_k=top_k)
    return result