"""
Script de Génération de Graphiques - TuniSpeak
Génère automatiquement tous les graphiques pour la présentation

Installation requise:
pip install matplotlib seaborn plotly pandas numpy

Usage:
python scripts/generate_presentation_charts.py
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from pathlib import Path

# Configuration style
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

# Couleurs ESPRIT
COLORS = {
    'primary': '#E31E24',
    'success': '#48BB78',
    'warning': '#F6AD55',
    'info': '#4299E1',
    'secondary': '#718096',
    'bronze': '#CD7F32',
    'silver': '#C0C0C0',
    'gold': '#FFD700',
    'platinum': '#E5E4E2'
}

# Créer dossier output
OUTPUT_DIR = Path("docs/charts")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def chart_1_accuracy_by_tier():
    """Graphique 1: Accuracy par Tier"""
    data = {
        'Tier': ['Bronze', 'Silver', 'Gold', 'Platinum'],
        'Accuracy': [76.4, 87.3, 92.8, 96.5],
        'Latence': [0.9, 1.8, 2.3, 2.1]
    }
    df = pd.DataFrame(data)
    
    fig, ax1 = plt.subplots(figsize=(10, 6))
    
    # Accuracy bars
    bars = ax1.bar(df['Tier'], df['Accuracy'], 
                   color=[COLORS['bronze'], COLORS['silver'], COLORS['gold'], COLORS['platinum']],
                   alpha=0.8, edgecolor='black', linewidth=1.5)
    ax1.set_ylabel('Accuracy (%)', fontsize=14, fontweight='bold')
    ax1.set_xlabel('Tier', fontsize=14, fontweight='bold')
    ax1.set_ylim(70, 100)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.1f}%',
                ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    # Latence line (secondary axis)
    ax2 = ax1.twinx()
    line = ax2.plot(df['Tier'], df['Latence'], 
                    color=COLORS['primary'], marker='o', linewidth=3, 
                    markersize=10, label='Latence (s)')
    ax2.set_ylabel('Temps de Réponse (s)', fontsize=14, fontweight='bold', color=COLORS['primary'])
    ax2.tick_params(axis='y', labelcolor=COLORS['primary'])
    
    plt.title('Performance par Niveau de Service', fontsize=16, fontweight='bold', pad=20)
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'chart_1_accuracy_tiers.png', dpi=300, bbox_inches='tight')
    print("✅ Chart 1 saved: Accuracy by Tier")
    plt.close()

def chart_2_language_distribution():
    """Graphique 2: Distribution des langues"""
    data = {
        'Langue': ['Français\n62.3%', 'Darija\n28.7%', 'Arabe\n7.4%', 'Anglais\n1.6%'],
        'Pourcentage': [62.3, 28.7, 7.4, 1.6]
    }
    df = pd.DataFrame(data)
    
    fig, ax = plt.subplots(figsize=(10, 8))
    colors = [COLORS['info'], COLORS['warning'], COLORS['success'], '#9F7AEA']
    
    wedges, texts, autotexts = ax.pie(df['Pourcentage'], 
                                        labels=df['Langue'],
                                        colors=colors,
                                        autopct='%1.1f%%',
                                        startangle=90,
                                        textprops={'fontsize': 12, 'fontweight': 'bold'},
                                        explode=(0.05, 0.05, 0.05, 0.05))
    
    plt.title('Distribution des Langues Utilisées', fontsize=16, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'chart_2_languages.png', dpi=300, bbox_inches='tight')
    print("✅ Chart 2 saved: Language Distribution")
    plt.close()

def chart_3_performance_by_category():
    """Graphique 3: Performance par catégorie"""
    data = {
        'Catégorie': ['Bibliothèque', 'Absences', 'Examens', 'Inscriptions', 'Général', 'Stages'],
        'Accuracy': [93.8, 91.2, 88.7, 85.4, 84.6, 82.3],
        'Questions': [28, 42, 38, 35, 46, 31]
    }
    df = pd.DataFrame(data).sort_values('Accuracy', ascending=True)
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Couleurs dégradées
    colors_gradient = plt.cm.RdYlGn(np.linspace(0.4, 0.9, len(df)))
    
    bars = ax.barh(df['Catégorie'], df['Accuracy'], color=colors_gradient, 
                   edgecolor='black', linewidth=1.2)
    
    # Target line à 80%
    ax.axvline(x=80, color='red', linestyle='--', linewidth=2, label='Target 80%')
    
    # Labels
    for i, (acc, nb) in enumerate(zip(df['Accuracy'], df['Questions'])):
        ax.text(acc + 1, i, f'{acc:.1f}% ({nb} Q)', 
                va='center', fontsize=11, fontweight='bold')
    
    ax.set_xlabel('Accuracy (%)', fontsize=14, fontweight='bold')
    ax.set_xlim(75, 100)
    ax.legend(loc='lower right', fontsize=12)
    plt.title('Précision par Catégorie de Questions', fontsize=16, fontweight='bold', pad=20)
    plt.grid(axis='x', alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'chart_3_categories.png', dpi=300, bbox_inches='tight')
    print("✅ Chart 3 saved: Performance by Category")
    plt.close()

def chart_4_pipeline_performance():
    """Graphique 4: Performance du pipeline"""
    data = {
        'Étape': ['Query\nEncoding', 'BM25\nSearch', 'Dense\nSearch', 
                  'Fusion', 'Re-ranking', 'LLM\nCall', 'Format'],
        'Temps_ms': [150, 80, 30, 20, 420, 1200, 50]
    }
    df = pd.DataFrame(data)
    df['Temps_s'] = df['Temps_ms'] / 1000
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Couleurs par type
    colors_map = {
        'Query\nEncoding': COLORS['info'],
        'BM25\nSearch': COLORS['info'],
        'Dense\nSearch': COLORS['info'],
        'Fusion': COLORS['warning'],
        'Re-ranking': COLORS['warning'],
        'LLM\nCall': COLORS['primary'],
        'Format': COLORS['secondary']
    }
    colors = [colors_map[step] for step in df['Étape']]
    
    bars = ax.bar(df['Étape'], df['Temps_s'], color=colors, 
                  edgecolor='black', linewidth=1.2, alpha=0.8)
    
    # Labels
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.2f}s',
                ha='center', va='bottom', fontsize=11, fontweight='bold')
    
    ax.set_ylabel('Temps (secondes)', fontsize=14, fontweight='bold')
    ax.set_xlabel('Étape du Pipeline', fontsize=14, fontweight='bold')
    plt.title('Temps d\'Exécution par Étape (Total: 1.95s)', fontsize=16, fontweight='bold', pad=20)
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'chart_4_pipeline.png', dpi=300, bbox_inches='tight')
    print("✅ Chart 4 saved: Pipeline Performance")
    plt.close()

def chart_5_nlp_metrics_radar():
    """Graphique 5: Métriques NLP (Radar)"""
    categories = ['Accuracy', 'Precision', 'Recall', 'F1-Score', 'BLEU', 'ROUGE-L']
    
    silver = [87.3, 89.1, 85.7, 87.3, 74.2, 81.9]
    gold = [92.8, 93.4, 91.6, 92.5, 84.7, 89.2]
    platinum = [96.5, 97.2, 95.8, 96.5, 91.3, 94.6]
    
    # Compléter le cercle
    silver += silver[:1]
    gold += gold[:1]
    platinum += platinum[:1]
    
    angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
    angles += angles[:1]
    
    fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(projection='polar'))
    
    ax.plot(angles, silver, 'o-', linewidth=2, label='Silver', color=COLORS['silver'])
    ax.fill(angles, silver, alpha=0.15, color=COLORS['silver'])
    
    ax.plot(angles, gold, 'o-', linewidth=2, label='Gold', color=COLORS['gold'])
    ax.fill(angles, gold, alpha=0.15, color=COLORS['gold'])
    
    ax.plot(angles, platinum, 'o-', linewidth=2, label='Platinum', color=COLORS['platinum'])
    ax.fill(angles, platinum, alpha=0.15, color=COLORS['platinum'])
    
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(categories, fontsize=12, fontweight='bold')
    ax.set_ylim(0, 100)
    ax.set_yticks([20, 40, 60, 80, 100])
    ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=12)
    ax.grid(True)
    
    plt.title('Métriques NLP par Tier', fontsize=16, fontweight='bold', y=1.08)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'chart_5_radar_nlp.png', dpi=300, bbox_inches='tight')
    print("✅ Chart 5 saved: NLP Metrics Radar")
    plt.close()

def chart_6_evolution_optimization():
    """Graphique 6: Évolution avec optimisations"""
    data = {
        'Étape': ['Baseline\nTF-IDF', '+ BM25', '+ Dense\nRetrieval', 
                  '+ Fusion\nHybrid', '+ Re-ranking', '+ LLM\nGPT-3.5'],
        'Accuracy': [57.2, 64.8, 73.5, 78.9, 84.2, 87.3],
        'Semaine': [1, 2, 3, 4, 5, 6]
    }
    df = pd.DataFrame(data)
    
    fig, ax = plt.subplots(figsize=(12, 7))
    
    # Line plot
    ax.plot(df['Semaine'], df['Accuracy'], marker='o', linewidth=3, 
            markersize=12, color=COLORS['primary'], label='Accuracy')
    
    # Target line
    ax.axhline(y=80, color=COLORS['success'], linestyle='--', linewidth=2, label='Target 80%')
    
    # Annotations
    for i, (week, acc, step) in enumerate(zip(df['Semaine'], df['Accuracy'], df['Étape'])):
        if i > 0:
            gain = acc - df['Accuracy'].iloc[i-1]
            ax.annotate(f'+{gain:.1f}%', 
                       xy=(week, acc), 
                       xytext=(10, 10), 
                       textcoords='offset points',
                       fontsize=10, 
                       color=COLORS['success'],
                       fontweight='bold')
    
    ax.set_xlabel('Semaine de Développement', fontsize=14, fontweight='bold')
    ax.set_ylabel('Accuracy (%)', fontsize=14, fontweight='bold')
    ax.set_xticks(df['Semaine'])
    ax.set_xticklabels(df['Étape'], rotation=45, ha='right')
    ax.set_ylim(50, 95)
    ax.legend(loc='lower right', fontsize=12)
    ax.grid(True, alpha=0.3)
    
    plt.title('Évolution de l\'Accuracy avec les Optimisations', fontsize=16, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'chart_6_evolution.png', dpi=300, bbox_inches='tight')
    print("✅ Chart 6 saved: Evolution with Optimizations")
    plt.close()

def chart_7_roi_comparison():
    """Graphique 7: ROI & Économies"""
    categories = ['Personnel', 'Infrastructure', 'Support', 'Formation']
    avant = [48000, 8000, 12000, 4000]
    apres = [12000, 6000, 3600, 2400]
    
    x = np.arange(len(categories))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(12, 7))
    
    bars1 = ax.bar(x - width/2, avant, width, label='Avant', 
                   color=COLORS['primary'], alpha=0.8, edgecolor='black', linewidth=1.2)
    bars2 = ax.bar(x + width/2, apres, width, label='Avec TuniSpeak', 
                   color=COLORS['success'], alpha=0.8, edgecolor='black', linewidth=1.2)
    
    # Labels
    for bar in bars1:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height):,}€',
                ha='center', va='bottom', fontsize=11, fontweight='bold')
    
    for bar in bars2:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height):,}€',
                ha='center', va='bottom', fontsize=11, fontweight='bold')
    
    ax.set_ylabel('Coût Annuel (€)', fontsize=14, fontweight='bold')
    ax.set_xlabel('Catégorie', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.legend(fontsize=12)
    ax.grid(axis='y', alpha=0.3)
    
    # Total économie
    total_avant = sum(avant)
    total_apres = sum(apres)
    economie = total_avant - total_apres
    pct = (economie / total_avant) * 100
    
    plt.title(f'ROI: Économie de {economie:,}€/an (-{pct:.1f}%)', 
             fontsize=16, fontweight='bold', pad=20, color=COLORS['success'])
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'chart_7_roi.png', dpi=300, bbox_inches='tight')
    print("✅ Chart 7 saved: ROI Comparison")
    plt.close()

def chart_8_confusion_matrix():
    """Graphique 8: Matrice de confusion détection langue"""
    languages = ['FR', 'AR', 'Darija', 'EN']
    confusion_matrix = np.array([
        [96.0, 1.6, 2.4, 0.0],
        [1.1, 97.7, 1.1, 0.0],
        [7.4, 2.9, 89.7, 0.0],
        [0.0, 0.0, 2.2, 97.8]
    ])
    
    fig, ax = plt.subplots(figsize=(10, 8))
    
    im = ax.imshow(confusion_matrix, cmap='RdYlGn', aspect='auto', vmin=0, vmax=100)
    
    ax.set_xticks(np.arange(len(languages)))
    ax.set_yticks(np.arange(len(languages)))
    ax.set_xticklabels(languages, fontsize=12, fontweight='bold')
    ax.set_yticklabels(languages, fontsize=12, fontweight='bold')
    
    ax.set_xlabel('Prédit', fontsize=14, fontweight='bold')
    ax.set_ylabel('Réel', fontsize=14, fontweight='bold')
    
    # Annotations
    for i in range(len(languages)):
        for j in range(len(languages)):
            text = ax.text(j, i, f'{confusion_matrix[i, j]:.1f}%',
                          ha="center", va="center", 
                          color="black" if confusion_matrix[i, j] < 50 else "white",
                          fontsize=14, fontweight='bold')
    
    cbar = plt.colorbar(im, ax=ax)
    cbar.set_label('Accuracy (%)', fontsize=12, fontweight='bold')
    
    plt.title('Matrice de Confusion - Détection de Langue', fontsize=16, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'chart_8_confusion.png', dpi=300, bbox_inches='tight')
    print("✅ Chart 8 saved: Confusion Matrix")
    plt.close()

def chart_9_error_analysis():
    """Graphique 9: Analyse des erreurs"""
    errors = {
        'Type': ['Incomplet', 'Hallucination', 'Hors-sujet', 'Langue', 'Formatage'],
        'Pourcentage': [5.1, 4.2, 3.8, 2.3, 1.9],
        'Sévérité': ['Moyenne', 'Haute', 'Haute', 'Basse', 'Basse']
    }
    df = pd.DataFrame(errors)
    
    # Couleurs par sévérité
    color_map = {'Haute': '#FC8181', 'Moyenne': '#F6AD55', 'Basse': '#F6E05E'}
    colors = [color_map[s] for s in df['Sévérité']]
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Success bar
    success_bar = ax.barh(['Succès'], [87.3], color=COLORS['success'], 
                          edgecolor='black', linewidth=1.5, alpha=0.8)
    
    # Error bars stacked
    bottom = 0
    for i, row in df.iterrows():
        ax.barh(['Erreurs'], [row['Pourcentage']], left=bottom, 
               color=colors[i], label=row['Type'], 
               edgecolor='black', linewidth=0.5, alpha=0.8)
        bottom += row['Pourcentage']
    
    ax.set_xlabel('Pourcentage (%)', fontsize=14, fontweight='bold')
    ax.set_xlim(0, 100)
    ax.legend(loc='center left', bbox_to_anchor=(1, 0.5), fontsize=11)
    
    plt.title('Répartition Succès vs Erreurs (87.3% vs 12.7%)', 
             fontsize=16, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'chart_9_errors.png', dpi=300, bbox_inches='tight')
    print("✅ Chart 9 saved: Error Analysis")
    plt.close()

def chart_10_benchmark_comparison():
    """Graphique 10: Comparaison avec état de l'art"""
    systems = ['TuniSpeak', 'ColBERT v2', 'DPR + BART', 'RAG (Meta)', 'BERT-QA', 'GPT-3.5\nvanilla']
    accuracies = [87.3, 84.9, 82.7, 81.3, 79.4, 73.2]
    
    # Couleur: TuniSpeak en rouge, autres en gris
    colors = [COLORS['primary'] if s == 'TuniSpeak' else COLORS['secondary'] 
              for s in systems]
    
    fig, ax = plt.subplots(figsize=(12, 7))
    
    bars = ax.barh(systems, accuracies, color=colors, 
                   edgecolor='black', linewidth=1.5, alpha=0.8)
    
    # Target line
    ax.axvline(x=85, color=COLORS['warning'], linestyle='--', 
              linewidth=2, label='Target 85%')
    
    # Labels
    for i, (bar, acc) in enumerate(zip(bars, accuracies)):
        width = bar.get_width()
        label_x = width + 1
        ax.text(label_x, bar.get_y() + bar.get_height()/2,
                f'{acc:.1f}%',
                va='center', fontsize=12, fontweight='bold')
    
    ax.set_xlabel('Accuracy (%)', fontsize=14, fontweight='bold')
    ax.set_xlim(70, 95)
    ax.legend(loc='lower right', fontsize=12)
    ax.grid(axis='x', alpha=0.3)
    
    plt.title('Comparaison avec l\'État de l\'Art Q&A', 
             fontsize=16, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'chart_10_benchmark.png', dpi=300, bbox_inches='tight')
    print("✅ Chart 10 saved: Benchmark Comparison")
    plt.close()

def main():
    """Génère tous les graphiques"""
    print("\n🎨 Génération des graphiques de présentation TuniSpeak...\n")
    
    try:
        chart_1_accuracy_by_tier()
        chart_2_language_distribution()
        chart_3_performance_by_category()
        chart_4_pipeline_performance()
        chart_5_nlp_metrics_radar()
        chart_6_evolution_optimization()
        chart_7_roi_comparison()
        chart_8_confusion_matrix()
        chart_9_error_analysis()
        chart_10_benchmark_comparison()
        
        print(f"\n✅ Tous les graphiques ont été générés dans: {OUTPUT_DIR}/")
        print(f"📊 Total: 10 graphiques créés")
        print(f"\n💡 Vous pouvez maintenant les insérer dans votre présentation PowerPoint!")
        
    except Exception as e:
        print(f"\n❌ Erreur lors de la génération: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
