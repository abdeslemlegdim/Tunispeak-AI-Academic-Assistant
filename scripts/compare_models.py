"""
Script pour comparer différents modèles de Q&A.
Ce script permet de tester la même question avec différents modèles et comparer les résultats.
"""
import sys
import os
from pathlib import Path

# Ajouter le répertoire parent au path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.qa import QASystem
from src.retrieval import HybridRetriever
from src.config import settings
import json
from datetime import datetime


# Liste des modèles à tester
MODELS_TO_TEST = [
    "gpt-3.5-turbo",
    "gpt-4",
    "gpt-4-turbo-preview",
    "gpt-4o",
    "gpt-4o-mini"
]


def test_question_with_models(question: str, language: str = "fr"):
    """
    Teste une question avec différents modèles.
    
    Args:
        question: La question à tester
        language: Langue de réponse (fr, ar, tn)
    """
    print("=" * 80)
    print(f"COMPARAISON DES MODÈLES")
    print(f"Question: {question}")
    print(f"Langue: {language}")
    print("=" * 80)
    print()
    
    # Initialiser le retriever (une seule fois)
    print("Initialisation du système de recherche...")
    retriever = HybridRetriever(
        model_name=settings.embedding_model,
        index_path=settings.index_path
    )
    
    # Charger l'index
    retriever.load_index(settings.index_path)
    
    # Récupérer les contextes (une seule fois pour tous les modèles)
    print("Recherche des contextes pertinents...\n")
    contexts = retriever.retrieve(question, top_k=settings.top_k_rerank)
    
    results = {}
    
    # Tester chaque modèle
    for model_name in MODELS_TO_TEST:
        print("-" * 80)
        print(f"MODÈLE: {model_name}")
        print("-" * 80)
        
        try:
            # Initialiser le QA system avec le modèle spécifique
            qa_system = QASystem(
                api_key=settings.openai_api_key,
                model=model_name,
                temperature=0.3,
                max_tokens=500
            )
            
            # Générer la réponse
            start_time = datetime.now()
            response = qa_system.answer_question(
                question=question,
                contexts=contexts,
                language=language
            )
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            # Afficher la réponse
            print(f"\n✓ Réponse ({duration:.2f}s):")
            print(response.get("answer", "Pas de réponse"))
            print(f"\nConfiance: {response.get('confidence', 0):.2%}")
            print(f"Sources: {len(response.get('sources', []))}")
            print()
            
            # Sauvegarder le résultat
            results[model_name] = {
                "answer": response.get("answer"),
                "confidence": response.get("confidence"),
                "sources": response.get("sources"),
                "duration": duration,
                "status": "success"
            }
            
        except Exception as e:
            print(f"\n✗ Erreur: {str(e)}\n")
            results[model_name] = {
                "status": "error",
                "error": str(e)
            }
    
    # Résumé comparatif
    print("=" * 80)
    print("RÉSUMÉ COMPARATIF")
    print("=" * 80)
    print()
    
    for model_name, result in results.items():
        if result["status"] == "success":
            print(f"✓ {model_name}:")
            print(f"  - Temps: {result['duration']:.2f}s")
            print(f"  - Confiance: {result['confidence']:.2%}")
            print(f"  - Longueur réponse: {len(result['answer'])} caractères")
        else:
            print(f"✗ {model_name}: {result['error']}")
        print()
    
    # Sauvegarder les résultats dans un fichier
    output_file = f"model_comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    output_path = Path("./logs") / output_file
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    comparison_data = {
        "question": question,
        "language": language,
        "timestamp": datetime.now().isoformat(),
        "results": results
    }
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(comparison_data, f, ensure_ascii=False, indent=2)
    
    print(f"Résultats sauvegardés dans: {output_path}")


def interactive_mode():
    """Mode interactif pour tester plusieurs questions."""
    print("=" * 80)
    print("MODE INTERACTIF - COMPARAISON DE MODÈLES")
    print("=" * 80)
    print()
    print("Commandes disponibles:")
    print("  - Entrez une question pour la tester avec tous les modèles")
    print("  - 'quit' ou 'exit' pour quitter")
    print("  - 'lang:fr' pour changer de langue (fr, ar, tn)")
    print()
    
    current_language = "fr"
    
    while True:
        try:
            user_input = input(f"\n[{current_language}] Question > ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("Au revoir!")
                break
            
            if user_input.startswith("lang:"):
                new_lang = user_input.split(":")[1].strip()
                if new_lang in ['fr', 'ar', 'tn']:
                    current_language = new_lang
                    print(f"Langue changée à: {current_language}")
                else:
                    print("Langue non supportée. Utilisez: fr, ar, ou tn")
                continue
            
            # Tester la question
            test_question_with_models(user_input, current_language)
            
        except KeyboardInterrupt:
            print("\nInterrompu. Au revoir!")
            break
        except Exception as e:
            print(f"Erreur: {e}")


def main():
    """Point d'entrée principal."""
    if len(sys.argv) > 1:
        # Mode ligne de commande avec question fournie
        question = " ".join(sys.argv[1:])
        test_question_with_models(question)
    else:
        # Mode interactif
        interactive_mode()


if __name__ == "__main__":
    main()
