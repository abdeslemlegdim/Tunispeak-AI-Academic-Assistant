"""
Script pour tester un modèle spécifique.
Utilisation: python test_single_model.py <modèle> <question>
"""
import sys
import os
from pathlib import Path

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.qa import QASystem
from src.retrieval import HybridRetriever
from src.config import settings
from datetime import datetime


def test_with_model(model_name: str, question: str, language: str = "fr"):
    """
    Teste une question avec un modèle spécifique.
    
    Args:
        model_name: Nom du modèle OpenAI (ex: gpt-3.5-turbo, gpt-4, etc.)
        question: La question à poser
        language: Langue de réponse (fr, ar, tn)
    """
    print("=" * 80)
    print(f"TEST DU MODÈLE: {model_name}")
    print("=" * 80)
    print(f"Question: {question}")
    print(f"Langue: {language}")
    print("=" * 80)
    print()
    
    try:
        # Initialiser le retriever
        print("📚 Initialisation du système de recherche...")
        retriever = HybridRetriever(
            model_name=settings.embedding_model,
            index_path=settings.index_path
        )
        
        # Charger l'index
        retriever.load_index(settings.index_path)
        
        # Récupérer les contextes
        print("🔍 Recherche des contextes pertinents...")
        contexts = retriever.retrieve(question, top_k=settings.top_k_rerank)
        print(f"   → {len(contexts)} contextes trouvés\n")
        
        # Initialiser le QA system
        print(f"🤖 Initialisation du modèle {model_name}...")
        qa_system = QASystem(
            api_key=settings.openai_api_key,
            model=model_name,
            temperature=0.3,
            max_tokens=500
        )
        
        # Générer la réponse
        print("💭 Génération de la réponse...\n")
        start_time = datetime.now()
        response = qa_system.answer_question(
            question=question,
            contexts=contexts,
            language=language
        )
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        # Afficher les résultats
        print("-" * 80)
        print("RÉPONSE:")
        print("-" * 80)
        print(response.get("answer", "Pas de réponse"))
        print()
        
        print("-" * 80)
        print("MÉTADONNÉES:")
        print("-" * 80)
        print(f"⏱️  Temps de réponse: {duration:.2f} secondes")
        print(f"📊 Confiance: {response.get('confidence', 0):.2%}")
        print(f"📄 Nombre de sources: {len(response.get('sources', []))}")
        print()
        
        # Afficher les sources
        sources = response.get("sources", [])
        if sources:
            print("-" * 80)
            print("SOURCES UTILISÉES:")
            print("-" * 80)
            for i, source in enumerate(sources, 1):
                print(f"{i}. {source.get('source', 'Unknown')} (Score: {source.get('relevance_score', 0):.2f})")
            print()
        
        # Afficher les guardrails
        guardrails = response.get("guardrails", {})
        if guardrails:
            print("-" * 80)
            print("CONTRÔLES DE SÉCURITÉ:")
            print("-" * 80)
            for check, passed in guardrails.items():
                status = "✓" if passed else "✗"
                print(f"{status} {check}")
            print()
        
        return response
        
    except Exception as e:
        print(f"❌ ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """Point d'entrée principal."""
    # Liste des modèles disponibles
    available_models = [
        "gpt-3.5-turbo",      # Rapide et économique
        "gpt-4",              # Plus intelligent mais plus lent
        "gpt-4-turbo",        # GPT-4 optimisé
        "gpt-4o",             # GPT-4 optimisé multimodal
        "gpt-4o-mini"         # Version mini de GPT-4o
    ]
    
    if len(sys.argv) < 3:
        print("Usage: python test_single_model.py <modèle> <question>")
        print("\nModèles disponibles:")
        for i, model in enumerate(available_models, 1):
            print(f"  {i}. {model}")
        print("\nExemple:")
        print('  python test_single_model.py gpt-3.5-turbo "Comment s\'inscrire à ESPRIT?"')
        print('  python test_single_model.py gpt-4 "Quels sont les horaires?"')
        sys.exit(1)
    
    model_name = sys.argv[1]
    question = " ".join(sys.argv[2:])
    
    # Détecter la langue (optionnel - peut être ajouté comme paramètre)
    language = "fr"  # Par défaut français
    
    # Tester avec le modèle
    test_with_model(model_name, question, language)


if __name__ == "__main__":
    main()
