# ============================================================================
# HEPHAESTUS AIRPORT - API BACKEND PRINCIPALE
# ============================================================================
# Fichier: backend/app/main.py
# Description: Configuration de l'application FastAPI et routes principales
# Responsabilités:
#   - Initialiser l'API FastAPI
#   - Configurer CORS pour le frontend
#   - Définir les routes de chat, health check et tools
#   - Intégrer l'orchestrateur MCP pour le traitement des messages

# Imports standards
from fastapi import FastAPI, HTTPException  # Framework web asynchrone
from fastapi.middleware.cors import CORSMiddleware  # CORS middleware pour les requêtes cross-origin
from app.models import ChatRequest, ChatResponse  # Modèles Pydantic pour validation
from app.mcp.orchestrator import MCPOrchestrator  # Orchestrateur MCP principal
from dotenv import load_dotenv  # Charger les variables d'environnement
import os  # Accès aux variables d'environnement

# Import optionnel de Ollama (peut ne pas être installé dans l'environnement)
try:
    import ollama  # type: ignore
except Exception:  # pragma: no cover - environnement sans Ollama
    ollama = None  # Ollama sera None s'il n'est pas disponible

# Charger les variables d'environnement du fichier .env
load_dotenv()

# ============================================================================
# CONFIGURATION DE L'APPLICATION FASTAPI
# ============================================================================

# Créer l'application FastAPI
app = FastAPI(
    title="Hephaestus Airport API",
    description="API pour l'agent conversationnel de transport aérien",
    version="1.0.0"
)

# Configurer CORS (Cross-Origin Resource Sharing)
# Permet au frontend de communiquer avec le backend sur des domaines différents
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:5173")],  # Frontend URL
    allow_credentials=True,  # Autoriser les cookies
    allow_methods=["*"],  # Tous les verbes HTTP (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Tous les headers personnalisés
)

# ============================================================================
# CONFIGURATION GLOBALE
# ============================================================================

# Modèle Ollama à utiliser (peut être surchargé via OLLAMA_MODEL env var)
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")

# Initialiser l'orchestrateur MCP (gestionnaire d'outils et d'interactions IA)
orchestrator = MCPOrchestrator()

# ============================================================================
# ROUTES D'INFORMATION GÉNÉRALE
# ============================================================================

@app.get("/")
async def root():
    """
    Endpoint racine - Vérification que l'API fonctionne.
    Retourne les informations de base du service.
    """
    return {
        "message": "Hephaestus Airport API",
        "status": "running",
        "model": OLLAMA_MODEL,
        "tools_available": orchestrator.get_available_tools()
    }


@app.get("/health")
async def health_check():
    """
    Endpoint de vérification d'état (health check).
    Teste la connexion à Ollama et retourne le statut détaillé du service.
    """
    try:
        # Vérifier la connexion à Ollama si disponible
        if ollama:
            ollama.list()  # Appel pour vérifier la connexion
            ollama_status = "connected"
        else:
            ollama_status = "unavailable"

        # Retourner un statut "healthy" ou "degraded" selon Ollama
        return {
            "status": "healthy" if ollama_status == "connected" else "degraded",
            "ollama": ollama_status,
            "model": OLLAMA_MODEL,
            "tools": len(orchestrator.get_available_tools())
        }
    except Exception as e:
        # Si Ollama n'est pas accessible, retourner une erreur 503 (Service Unavailable)
        raise HTTPException(status_code=503, detail=f"Ollama not available: {str(e)}")

# ============================================================================
# ROUTES DE CHAT (ENDPOINT PRINCIPAL DU CHATBOT)
# ============================================================================

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Endpoint principal du chatbot avec MCP.
    Traite les messages utilisateurs, décide quels outils utiliser, et retourne une réponse.
    
    Args:
        request: ChatRequest contenant:
            - message: Le message utilisateur
            - conversation_history: L'historique des messages précédents
        
    Returns:
        ChatResponse contenant:
            - response: La réponse textuelle du chatbot
            - tool_used: L'outil utilisé (search_flights, get_flight_status, etc.)
            - data: Les données brutes retournées par l'outil
            - sources: Les sources d'où proviennent les données (URLs, APIs, etc.)
    """
    try:
        # Convertir l'historique des messages en format dict pour l'orchestrateur
        conversation_history = [
            {"role": msg.role, "content": msg.content}
            for msg in request.conversation_history
        ]
        
        # Traiter le message avec l'orchestrateur MCP
        # L'orchestrateur va:
        # 1. Analyser l'intention de l'utilisateur
        # 2. Extraire les codes IATA et paramètres pertinents
        # 3. Décider quels outils utiliser
        # 4. Exécuter les outils si Ollama est disponible, sinon utiliser la détection heuristique
        # 5. Formatter la réponse de manière lisible
        result = await orchestrator.process_message(
            user_message=request.message,
            conversation_history=conversation_history
        )
        
        # Construire et retourner la réponse
        return ChatResponse(
            response=result["response"],  # Texte de la réponse formatée
            tool_used=result.get("tool_used"),  # Nom de l'outil utilisé
            data=result.get("data"),  # Données brutes de l'outil
            sources=result.get("sources")  # Sources des données
        )
        
    except Exception as e:
        # Log l'erreur et retourner une réponse d'erreur 500
        print(f"❌ Erreur: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

# ============================================================================
# ROUTES DE GESTION DES MODÈLES ET OUTILS
# ============================================================================

@app.get("/models")
async def list_models():
    """
    Liste tous les modèles Ollama disponibles.
    Utile pour permettre à l'utilisateur de changer de modèle.
    """
    try:
        # Si Ollama n'est pas disponible, retourner une liste vide
        if not ollama:
            return {"models": []}

        # Récupérer la liste des modèles depuis Ollama
        models = ollama.list()
        return {"models": [model["name"] for model in models.get("models", [])]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@app.get("/tools")
async def list_tools():
    """
    Liste tous les outils disponibles pour l'agent IA.
    Retourne la description et les paramètres de chaque outil.
    """
    # Récupérer le dictionnaire des outils depuis l'orchestrateur
    tools = orchestrator.tool_registry.tools
    
    # Formater et retourner les outils
    return {
        "tools": [
            {
                "name": name,  # search_flights, get_flight_status, etc.
                "description": info["description"],  # Description de ce que fait l'outil
                "parameters": info["parameters"]  # Paramètres acceptés (format OpenAI)
            }
            for name, info in tools.items()
        ]
    }

# ============================================================================
# POINT D'ENTRÉE DE L'APPLICATION
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    # Démarrer le serveur Uvicorn
    uvicorn.run(
        app,  # Application FastAPI
        host=os.getenv("BACKEND_HOST", "0.0.0.0"),  # Écouter sur 0.0.0.0 (tous les IPs)
        port=int(os.getenv("BACKEND_PORT", 8000))  # Port 8000 par défaut
    )