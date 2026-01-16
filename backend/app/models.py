# ============================================================================
# HEPHAESTUS AIRPORT - MODÈLES DE DONNÉES
# ============================================================================
# Fichier: backend/app/models.py
# Description: Définition des modèles Pydantic pour validation des données
# Responsabilités:
#   - Valider les requêtes HTTP (ChatRequest, FlightSearchRequest)
#   - Valider les réponses HTTP (ChatResponse, FlightSearchResponse)
#   - Documenter automatiquement l'API via les docstrings

from pydantic import BaseModel, Field  # Framework de validation de données
from typing import Optional, List, Any  # Types Python pour typage
from datetime import datetime  # Type datetime pour les timestamps

# ============================================================================
# MODÈLES POUR LA CONVERSATION (CHAT)
# ============================================================================

class ChatMessage(BaseModel):
    """
    Représente un message dans l'historique de conversation.
    
    Attributes:
        role: "user" ou "assistant" (qui a écrit le message)
        content: Le contenu textuel du message
    """
    role: str  # "user" ou "assistant"
    content: str  # Texte du message


class ChatRequest(BaseModel):
    """
    Requête HTTP pour envoyer un message au chatbot.
    
    Attributes:
        message: Le message utilisateur à traiter
        conversation_history: Historique des messages précédents (optionnel)
    """
    message: str  # Message actuel de l'utilisateur
    conversation_history: List[ChatMessage] = Field(default_factory=list)  # Historique des messages


class ChatResponse(BaseModel):
    """
    Réponse HTTP du chatbot.
    
    Attributes:
        response: La réponse textuelle formatée
        tool_used: Outil utilisé pour générer la réponse (optionnel)
        data: Données brutes retournées par l'outil (optionnel)
        sources: URLs/sources d'où proviennent les données (optionnel)
    """
    response: str  # Réponse formatée du chatbot
    tool_used: Optional[str] = None  # Outil utilisé (search_flights, etc.)
    data: Optional[Any] = None  # Données brutes de l'outil
    sources: Optional[List[str]] = None  # Sources (URLs, APIs)

# ============================================================================
# MODÈLES POUR LES VOLS
# ============================================================================

class Flight(BaseModel):
    """
    Représente un vol avec tous ses détails.
    
    Attributes:
        flight_number: Code du vol (ex: AF1234)
        airline: Compagnie aérienne (ex: Air France)
        departure: Aéroport de départ
        arrival: Aéroport d'arrivée
        departure_time: Heure de départ (format HH:MM)
        arrival_time: Heure d'arrivée (format HH:MM)
        price: Prix du vol en euros (optionnel)
        status: Statut du vol (optionnel)
        duration: Durée du vol (optionnel)
    """
    flight_number: str  # Code du vol (ex: AF1234)
    airline: str  # Compagnie aérienne
    departure: str  # Code IATA du départ
    arrival: str  # Code IATA de l'arrivée
    departure_time: str  # Heure de départ (HH:MM)
    arrival_time: str  # Heure d'arrivée (HH:MM)
    price: Optional[float] = None  # Prix en euros
    status: Optional[str] = None  # Statut (on-time, delayed, cancelled)
    duration: Optional[str] = None  # Durée du vol (ex: 2h30m)


class FlightSearchRequest(BaseModel):
    """
    Requête de recherche de vols.
    
    Attributes:
        origin: Code IATA de l'aéroport de départ
        destination: Code IATA de l'aéroport d'arrivée
        date: Date du vol (format YYYY-MM-DD, optionnel)
        passengers: Nombre de passagers (par défaut 1)
    """
    origin: str  # Code IATA du départ (ex: CDG)
    destination: str  # Code IATA de l'arrivée (ex: JFK)
    date: Optional[str] = None  # Date au format YYYY-MM-DD
    passengers: int = 1  # Nombre de passagers


class FlightSearchResponse(BaseModel):
    """
    Réponse contenant les résultats de recherche de vols.
    
    Attributes:
        flights: Liste des vols trouvés
        count: Nombre total de vols
        source: Source des données (web scraping, API, etc.)
    """
    flights: List[Flight]  # Liste des vols
    count: int  # Nombre total de vols trouvés
    source: str = "web_scraping"  # Source des données

# ============================================================================
# MODÈLES POUR LES AÉROPORTS
# ============================================================================

class Airport(BaseModel):
    """
    Représente un aéroport avec ses informations basiques.
    
    Attributes:
        code: Code IATA de l'aéroport (ex: CDG)
        name: Nom complet de l'aéroport
        city: Ville de l'aéroport
        country: Pays de l'aéroport
    """
    code: str  # Code IATA (ex: CDG)
    name: str  # Nom complet (ex: Paris Charles de Gaulle)
    city: str  # Ville
    country: str  # Pays


class AirportInfo(BaseModel):
    """
    Informations détaillées sur un aéroport.
    
    Attributes:
        airport: Informations basiques de l'aéroport
        status: Statut opérationnel (operational, weather_delays, etc.)
        delays: Description des retards (optionnel)
        weather: Conditions météorologiques (optionnel)
    """
    airport: Airport  # Informations basiques
    status: str = "operational"  # Statut opérationnel
    delays: Optional[str] = None  # Informations sur les retards
    weather: Optional[str] = None  # Conditions météorologiques

# ============================================================================
# MODÈLES POUR LES OUTILS (TOOL CALLING)
# ============================================================================

class ToolCall(BaseModel):
    """
    Représente un appel à un outil par l'IA.
    
    Attributes:
        tool_name: Nom de l'outil à appeler
        parameters: Dictionnaire des paramètres pour l'outil
    """
    tool_name: str  # Nom de l'outil (search_flights, get_flight_status, etc.)
    parameters: dict  # Paramètres de l'outil


class ToolResult(BaseModel):
    """
    Résultat d'l'exécution d'un outil.
    
    Attributes:
        success: Vrai si l'outil s'est exécuté avec succès
        data: Données retournées par l'outil (optionnel)
        error: Message d'erreur s'il y a eu un problème (optionnel)
    """
    success: bool  # Exécution réussie ou non
    data: Optional[dict] = None  # Données retournées
    error: Optional[str] = None  # Message d'erreur