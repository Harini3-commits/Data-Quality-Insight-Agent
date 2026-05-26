import os
from typing import List, Dict, Any, Optional

import chromadb
from chromadb.config import Settings

from app.services.llm_service import LLMService


class RAGService:
    """
    Service RAG (Retrieval-Augmented Generation) basé sur ChromaDB + Ollama.
    - On indexe des "documents" textuels (un par fichier CSV métier par exemple).
    - On peut ensuite faire une requête en langage naturel et récupérer les documents les plus pertinents.
    - On combine la question + les documents trouvés pour appeler le LLM.
    """

    # Dossier où ChromaDB va stocker sa base (persistante)
    CHROMA_DIR = os.path.join("data", "chromadb")

    # Nom de la collection principale
    COLLECTION_NAME = "csv_insights"

    _client = None
    _collection = None

    @classmethod
    def _get_client(cls):
        """
        Initialise une instance de client ChromaDB (persistant sur disque).
        """
        if cls._client is None:
            os.makedirs(cls.CHROMA_DIR, exist_ok=True)
            cls._client = chromadb.PersistentClient(
                path=cls.CHROMA_DIR,
                settings=Settings(
                    anonymized_telemetry=False,
                ),
            )
        return cls._client

    @classmethod
    def _get_collection(cls):
        """
        Récupère (ou crée) la collection ChromaDB pour nos documents.
        """
        if cls._collection is None:
            client = cls._get_client()
            cls._collection = client.get_or_create_collection(
                name=cls.COLLECTION_NAME,
                metadata={"description": "Documents liés aux CSV métier (Lidl, Burger King, Auto-école)"}
            )
        return cls._collection

    @classmethod
    def index_document(
        cls,
        doc_id: str,
        text: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Ajoute ou met à jour un document dans la base ChromaDB.
        - doc_id : identifiant unique (ex: "lidl", "burger-king", "auto-ecole")
        - text : contenu textuel (résumé, description, infos importantes)
        - metadata : dict (par exemple {"source": "lidl-produits.csv"})
        """
        collection = cls._get_collection()

        if metadata is None:
            metadata = {}

        # On supprime l'ancien doc avec le même id s'il existe
        try:
            existing = collection.get(ids=[doc_id])
            if existing and existing.get("ids"):
                collection.delete(ids=[doc_id])
        except Exception:
            pass

        collection.add(
            ids=[doc_id],
            documents=[text],
            metadatas=[metadata],
        )

    @classmethod
    def index_default_csv_docs(cls) -> None:
        """
        Crée des documents "de base" pour les 3 CSV métier (Lidl, Burger King, Auto-école).
        Idéalement, on pourrait générer ces textes à partir des vraies stats,
        mais pour l'instant on met des descriptions riches à la main.
        """
        lidl_text = (
            "Données Lidl : fichier lidl-produits.csv contenant des produits de supermarché. "
            "Colonnes : Produit, Categorie, Prix_Euro, Stock, Date_peremption, Promotion, Fournisseur. "
            "On peut analyser les prix par catégorie, les stocks, les promotions actives, et repérer des produits chers."
        )

        bk_text = (
            "Données Burger King : fichier burger-king-menu.csv contenant les éléments du menu. "
            "Colonnes : Item, Category, Calories, Fat Calories, Fat (g), Saturated Fat (g), Trans Fat (g), "
            "Cholesterol (mg), Sodium (mg), Total Carb (g), Dietary Fiber (g), Sugars (g), Protein (g), Weight Watchers. "
            "On peut analyser les calories par catégorie, les produits les plus gras, et les options plus légères."
        )

        auto_text = (
            "Données Auto-école : fichier auto-ecole-eleves.csv avec des élèves d'une auto-école. "
            "Colonnes : ID_Eleve, Nom, Prenom, Date_naissance, Date_inscription, Heures_conduite, Heures_restantes, "
            "Examen_code, Date_examen_code, Examen_pratique, Montant_paye, Montant_restant, Moniteur, Formule. "
            "On peut analyser les heures de conduite par moniteur, les montants payés et restants, et la réussite aux examens."
        )

        cls.index_document(
            doc_id="lidl",
            text=lidl_text,
            metadata={"source": "lidl-produits.csv", "type": "csv_métier"},
        )

        cls.index_document(
            doc_id="burger-king",
            text=bk_text,
            metadata={"source": "burger-king-menu.csv", "type": "csv_métier"},
        )

        cls.index_document(
            doc_id="auto-ecole",
            text=auto_text,
            metadata={"source": "auto-ecole-eleves.csv", "type": "csv_métier"},
        )

    @classmethod
    def query_documents(
        cls,
        query_text: str,
        scope: Optional[str] = None,
        top_k: int = 3,
    ) -> List[Dict[str, Any]]:
        """
        Recherche les documents les plus pertinents pour une question donnée.
        - scope : filtrer par "lidl" / "burger-king" / "auto-ecole" / None (tous).
        Retourne une liste de dicts {id, document, metadata, distance}.
        """
        collection = cls._get_collection()

        where = None
        if scope == "lidl":
            where = {"source": "lidl-produits.csv"}
        elif scope == "burger-king":
            where = {"source": "burger-king-menu.csv"}
        elif scope in {"auto-ecole", "auto_ecole"}:
            where = {"source": "auto-ecole-eleves.csv"}

        results = collection.query(
            query_texts=[query_text],
            n_results=top_k,
            where=where,
        )

        docs = []
        ids = results.get("ids", [[]])[0]
        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        for doc_id, doc_text, meta, dist in zip(ids, documents, metadatas, distances):
            docs.append(
                {
                    "id": doc_id,
                    "content": doc_text,
                    "metadata": meta,
                    "distance": dist,
                }
            )

        return docs

    @classmethod
    def generate_rag_answer(
        cls,
        question: str,
        scope: Optional[str] = None,
        top_k: int = 3,
    ) -> Dict[str, Any]:
        """
        Fait une requête RAG complète :
        - recherche des documents pertinents avec ChromaDB
        - construit un prompt combinant la question + le contexte
        - appelle Ollama via LLMService pour générer la réponse finale
        """
        # 1) S'assurer que les docs de base sont indexés
        cls.index_default_csv_docs()

        # 2) Récupérer les docs les plus pertinents
        retrieved_docs = cls.query_documents(question, scope=scope, top_k=top_k)

        if not retrieved_docs:
            answer = (
                "Je n'ai trouvé aucun document pertinent pour cette question. "
                "Vérifie le scope ou ajoute des documents dans la base RAG."
            )
            return {
                "question": question,
                "scope": scope,
                "retrieved_docs": [],
                "answer": answer,
            }

        # Construire un contexte textuel
        context_parts = []
        for d in retrieved_docs:
            meta_str = ", ".join([f"{k}={v}" for k, v in (d["metadata"] or {}).items()])
            context_parts.append(f"[DOC ID={d['id']} | {meta_str}]\n{d['content']}\n")

        context_text = "\n".join(context_parts)

        # Prompt pour le LLM
        prompt = f"""
Tu es un assistant data analyst qui travaille avec des fichiers CSV métiers (Lidl, Burger King, Auto-école).

Contexte :
{context_text}

Question utilisateur :
{question}

En t'appuyant uniquement sur le contexte ci-dessus, réponds de manière claire et structurée en français.
- Donne des explications courtes.
- Si la réponse exacte n'est pas dans le contexte, explique ce qu'on pourrait analyser ou calculer à partir des données.
"""

        llm_answer = LLMService.generate_insights(prompt)

        return {
            "question": question,
            "scope": scope,
            "retrieved_docs": retrieved_docs,
            "answer": llm_answer,
        }