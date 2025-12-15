# TuniSpeak - Mode Démo Rapide (Sans ML)

Pour tester l'interface rapidement sans télécharger les gros modèles ML, vous pouvez utiliser le mode démo.

## Option 1 : Mode Démo Simple (Recommandé pour test)

Créez `demo_server.py` :

```python
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

app = FastAPI(title="TuniSpeak Demo")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    ui_path = Path("src/ui/index.html")
    if ui_path.exists():
        return FileResponse(ui_path)
    return HTMLResponse("<h1>TuniSpeak Demo</h1>")

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "version": "0.1.0-demo",
        "indexed": False,
        "supported_languages": ["fr", "ar", "tn"]
    }

@app.post("/ask")
async def ask(request: dict):
    return {
        "question": request.get("question", ""),
        "answer": "Mode démo : Le serveur complet est en cours de téléchargement des modèles ML (1.11 GB). Cela prend environ 20-30 minutes la première fois. Les prochains démarrages seront rapides!",
        "sources": [],
        "confidence": 0.0,
        "language": "fr"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

Lancez avec : `py demo_server.py`

## Option 2 : Attendre (Recommandé pour production)

Le téléchargement est à 98%, il reste moins de 2 minutes. Une fois terminé :
- ✅ Le serveur démarrera normalement
- ✅ Les prochains démarrages seront rapides (modèle en cache)
- ✅ Toutes les fonctionnalités seront disponibles

## Progression actuelle

Le modèle est téléchargé à **98%** (1.09 GB / 1.11 GB)

Temps estimé : 1-2 minutes

## Après le premier démarrage

Le modèle sera en cache dans :
`C:\Users\msi\.cache\huggingface\hub\`

Les prochains démarrages prendront seulement 10-20 secondes au lieu de 20-30 minutes.
