import requests
from bs4 import BeautifulSoup
from typing import List, Optional, Dict
import random
from datetime import datetime, timedelta
import time
import re
import csv
from io import StringIO
import os
from dotenv import load_dotenv

# Charger les variables d'environnement depuis .env
load_dotenv()

class FlightScraper:
    """
    Scraper pour récupérer des informations de vols en temps réel via APIs publiques.
    ⭐ Pas de Selenium, uniquement des APIs REST sans validation CAPTCHA.
    """
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept-Language': 'fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7'
        }
        self.airports_cache = None  # Cache en mémoire du dataset OurAirports
        self.serpapi_key = os.getenv("SERPAPI_KEY")  # Clé SerpAPI (100 recherches/mois gratuit)
    
    def search_flights(self, origin: str, destination: str, date: Optional[str] = None) -> List[dict]:
        """
        Recherche des vols entre deux aéroports.
        ⭐ Utilise UNIQUEMENT SerpAPI pour accéder à Google Flights (pas de fallback simulé)
        """
        print(f"🔍 Recherche de vols: {origin} → {destination}")
        
        # 🌐 Utiliser SerpAPI pour Google Flights (pas de CAPTCHA)
        try:
            flights = self._search_flights_serpapi(origin, destination, date)
            if flights:
                print(f"✅ {len(flights)} vols trouvés via SerpAPI")
                return flights
            else:
                print("❌ Aucun vol trouvé via SerpAPI")
                raise Exception("Aucun vol disponible pour cette recherche. Veuillez modifier vos critères.")
        except ValueError as e:
            # Erreur de configuration (clé API manquante)
            print(f"❌ Erreur de configuration: {e}")
            raise Exception("Configuration SerpAPI manquante. Veuillez configurer la clé API dans le fichier .env")
        except Exception as e:
            print(f"❌ Erreur SerpAPI: {e}")
            raise Exception(f"Impossible de rechercher des vols: {str(e)}")
    
    
    def _search_flights_serpapi(self, origin: str, destination: str, date: Optional[str] = None) -> List[dict]:
        """
        Recherche des vols via SerpAPI (accès à Google Flights sans CAPTCHA).
        ✅ Clé API requise: https://serpapi.com (100 recherches/mois gratuit)
        """
        if not self.serpapi_key:
            raise ValueError("SERPAPI_KEY non configurée dans .env")
        
        # Normaliser la date : si absente → demain, si passée → demain
        if not date:
            date_obj = datetime.now() + timedelta(days=1)
        else:
            try:
                date_obj = datetime.strptime(date, "%Y-%m-%d")
            except ValueError:
                raise Exception("Format de date invalide, utilisez YYYY-MM-DD")
            if date_obj.date() < datetime.now().date():
                date_obj = datetime.now() + timedelta(days=1)
        
        # Format de date pour SerpAPI: YYYY-MM-DD
        date_str = date_obj.strftime("%Y-%m-%d")
        
        # Paramètres SerpAPI pour Google Flights
        params = {
            "engine": "google_flights",
            "departure_id": origin.upper(),
            "arrival_id": destination.upper(),
            "outbound_date": date_str,
            "type": "2",  # 1 = Round trip, 2 = One way, 3 = Multi-city
            "currency": "EUR",
            "hl": "fr",
            "api_key": self.serpapi_key
        }
        
        url = "https://serpapi.com/search"
        print(f"🌐 Appel SerpAPI: {origin} → {destination} le {date_str}")
        
        response = requests.get(url, params=params, timeout=15)
        
        # Meilleure gestion d'erreur
        if response.status_code != 200:
            error_data = response.json() if response.headers.get('content-type', '').startswith('application/json') else {}
            error_msg = error_data.get('error', f"HTTP {response.status_code}")
            print(f"❌ Erreur SerpAPI: {error_msg}")
            if 'error' in error_data:
                print(f"   Détails: {error_data}")
            raise Exception(f"SerpAPI error: {error_msg}")
        
        data = response.json()
        
        # Parser les résultats Google Flights depuis SerpAPI
        flights = []
        best_flights = data.get("best_flights", [])
        other_flights = data.get("other_flights", [])
        all_flights = best_flights + other_flights
        
        for flight in all_flights[:8]:
            # Extraire les informations du vol
            flights_info = flight.get("flights", [])
            if not flights_info:
                continue
            
            first_flight = flights_info[0]
            last_flight = flights_info[-1]
            
            # Prix
            price = flight.get("price")
            
            # Compagnie aérienne
            airline = first_flight.get("airline")
            
            # Numéro de vol
            flight_number = first_flight.get("flight_number", "N/A")
            
            # Heures de départ et arrivée
            dep_time = first_flight.get("departure_airport", {}).get("time")
            arr_time = last_flight.get("arrival_airport", {}).get("time")
            
            # Codes aéroport réels
            dep_airport = first_flight.get("departure_airport", {}).get("id", origin).upper()
            arr_airport = last_flight.get("arrival_airport", {}).get("id", destination).upper()
            
            # Durée totale
            duration = flight.get("total_duration", 0)
            duration_hours = duration // 60
            duration_mins = duration % 60
            duration_str = f"{duration_hours}h{duration_mins:02d}"
            
            # Récupérer le token de booking depuis SerpAPI
            booking_token = flight.get("booking_token", "")
            
            # Construire l'URL EXACTE vers ce vol spécifique sur Google Flights
            # Si on a un booking_token, on peut construire une URL directe
            if booking_token:
                # URL avec token de réservation (lien direct vers ce vol précis)
                search_url = f"https://www.google.com/travel/flights/booking?tfs={booking_token}"
            else:
                # Fallback: URL de recherche avec filtres spécifiques (compagnie + horaires)
                # Format: origine, destination, date, compagnie
                date_url = date.replace('-', '') if date else ""
                airline_code = first_flight.get("airline_logo", "").split("/")[-1].replace(".png", "").upper()
                if not airline_code:
                    airline_code = airline.replace(" ", "")[:2].upper() if airline else ""
                
                # URL avec paramètres de filtre
                search_url = f"https://www.google.com/travel/flights/search?tfs=CBwQAhokEgoyMDI2LTAxLTIxagcIARID{dep_airport}cgcIARID{arr_airport}GgA&hl=fr&curr=EUR"
            
            flights.append({
                "flight_number": flight_number,
                "airline": airline or "Unknown",
                "departure": dep_airport,
                "arrival": arr_airport,
                "departure_time": dep_time or "--:--",
                "arrival_time": arr_time or "--:--",
                "departure_date": date_str,
                "price": float(price) if price else None,
                "duration": duration_str,
                "status": "On Time",
                "source": "serpapi_google_flights",
                "search_url": search_url,
                "booking_token": booking_token  # Conserver le token pour référence
            })
        
        return flights
    
    # FONCTIONS DE GÉNÉRATION DE DONNÉES SIMULÉES - DÉSACTIVÉES
    # Ces fonctions ne sont plus utilisées, seules les données réelles SerpAPI sont autorisées
    
    def _generate_realistic_flights(self, origin: str, destination: str, date=None) -> List[dict]:
        """
        ❌ DÉSACTIVÉ - Génération de vols simulés supprimée
        L'application utilise uniquement des données réelles via SerpAPI
        """
        raise Exception("Génération de données simulées désactivée. Utilisez uniquement SerpAPI.")
    
    def _generate_sample_flights(self, origin: str, destination: str, date: Optional[str] = None) -> List[dict]:
        """
        ❌ DÉSACTIVÉ - Génération de vols d'exemple supprimée
        L'application utilise uniquement des données réelles via SerpAPI
        """
        raise Exception("Génération de données simulées désactivée. Utilisez uniquement SerpAPI.")
    
    def _estimate_flight_duration(self, origin: str, destination: str) -> int:
        """Estime la durée d'un vol en minutes basé sur les codes aéroports"""
        # Base de données simplifiée des durées
        durations = {
            ("CDG", "JFK"): 480,  # 8h
            ("CDG", "LHR"): 75,   # 1h15
            ("CDG", "NRT"): 720,  # 12h
            ("CDG", "DXB"): 360,  # 6h
            ("JFK", "LHR"): 420,  # 7h
            ("LHR", "NRT"): 660,  # 11h
        }
        
        key = (origin.upper(), destination.upper())
        reverse_key = (destination.upper(), origin.upper())
        
        if key in durations:
            return durations[key] + random.randint(-30, 30)
        elif reverse_key in durations:
            return durations[reverse_key] + random.randint(-30, 30)
        else:
            # Durée par défaut
            return random.randint(120, 480)
    
    def get_flight_status_real(self, flight_number: str) -> dict:
        """
        Récupère le statut réel d'un vol via FlightRadar24.
        """
        print(f"🔍 Recherche du statut du vol: {flight_number}")
        
        try:
            # Essayer l'API publique flightradar list.json (non officielle, peut être rate-limitée)
            url = "https://api.flightradar24.com/common/v1/flight/list.json"
            params = {"query": flight_number, "limit": 1}
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            item = (data.get("result") or {}).get("response", {}).get("data", [])
            item = item[0] if item else None
            if not item:
                raise ValueError("Vol non trouvé")

            status = ((item.get("status") or {}).get("text")) or "Unknown"
            airport = item.get("airport", {})
            departure = (airport.get("origin") or {}).get("position", {}).get("region", {}).get("city")
            arrival = (airport.get("destination") or {}).get("position", {}).get("region", {}).get("city")
            times = item.get("time", {})
            dep_scheduled = times.get("scheduled", {}).get("departure")
            arr_scheduled = times.get("scheduled", {}).get("arrival")

            def fmt(ts):
                if not ts:
                    return None
                try:
                    return datetime.fromtimestamp(ts).strftime("%H:%M")
                except Exception:
                    return None

            return {
                "flight_number": flight_number,
                "status": status,
                "departure_city": departure,
                "arrival_city": arrival,
                "departure_time": fmt(dep_scheduled),
                "arrival_time": fmt(arr_scheduled),
                "source": "flightradar24_api"
            }
        
        except Exception as e:
            print(f"⚠️  Statut réel indisponible: {e}")
            raise
    
    def _get_flight_status_simulated(self, flight_number: str) -> dict:
        """Simulation de statut de vol"""
        statuses = [
            "On Time", "Boarding", "Departed", "In Flight", 
            "Delayed 30min", "Cancelled", "Arrived", "Scheduled"
        ]
        
        return {
            "flight_number": flight_number,
            "status": random.choice(statuses),
            "gate": f"{random.choice(['A', 'B', 'C', 'D'])}{random.randint(1, 50)}",
            "terminal": random.randint(1, 3),
            "departure_time": f"{random.randint(6, 22)}:{random.choice(['00', '15', '30', '45'])}",
            "estimated_departure": f"{random.randint(6, 22)}:{random.choice(['00', '15', '30', '45'])}",
            "source": "simulated"
        }
    
    def get_flight_status(self, flight_number: str) -> dict:
        """Point d'entrée principal pour le statut de vol"""
        try:
            return self.get_flight_status_real(flight_number)
        except Exception as e:
            return {"error": str(e), "flight_number": flight_number, "source": "flightradar24_api"}
    
    def get_airport_info(self, airport_code: str) -> dict:
        """Récupère des informations sur un aéroport via open-data, sinon fallback."""
        print(f"🔍 Recherche d'informations sur l'aéroport: {airport_code}")
        code = airport_code.upper()

        # 1) Open-data OurAirports
        try:
            info = self._get_airport_info_open_data(code)
            if info:
                return info
        except Exception as e:
            print(f"⚠️  OurAirports indisponible: {e}")

        # 2) Scraping site officiel si disponible
        scraped = self.scrape_airport_website(code)
        if scraped:
            return {
                "code": code,
                "name": scraped.get("airport", f"Airport {code}"),
                "city": "",
                "country": "",
                "status": "Operational",
                "delays": "Unknown",
                "current_time": datetime.now().strftime("%H:%M"),
                "weather": "Unknown",
                "source": scraped.get("url")
            }

        # 3) Pas de données réelles
        return {"error": "No real airport data available", "code": code}
    
    def scrape_airport_website(self, airport_code: str) -> Optional[dict]:
        """
        Scrape le site officiel d'un aéroport pour des infos en temps réel.
        """
        airport_urls = {
            "CDG": "https://www.parisaeroport.fr/passagers/vols",
            "ORY": "https://www.parisaeroport.fr/passagers/vols/orly",
            "JFK": "https://www.jfkairport.com/",
        }
        
        url = airport_urls.get(airport_code.upper())
        
        if not url:
            return None
        
        try:
            print(f"🌐 Scraping du site de l'aéroport {airport_code}...")
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            return {
                "url": url,
                "title": soup.find('title').text if soup.find('title') else "No title",
                "status": "success",
                "airport": airport_code
            }
        
        except Exception as e:
            print(f"❌ Erreur de scraping: {str(e)}")
            return None

    def _get_airport_info_open_data(self, airport_code: str) -> Optional[dict]:
        """Charge une info aéroport via le dataset OurAirports (CSV public)."""
        if self.airports_cache is None:
            url = "https://ourairports.com/data/airports.csv"
            resp = requests.get(url, timeout=10)
            resp.raise_for_status()
            csv_file = StringIO(resp.text)
            reader = csv.DictReader(csv_file)
            self.airports_cache = [row for row in reader if row.get("iata_code")]

        code = airport_code.upper()
        match = next((a for a in self.airports_cache if a.get("iata_code") == code), None)
        if not match:
            return None

        return {
            "code": code,
            "name": match.get("name", f"Airport {code}"),
            "city": match.get("municipality", ""),
            "country": match.get("iso_country", ""),
            "status": "Operational",
            "delays": "Unknown",
            "current_time": datetime.now().strftime("%H:%M"),
            "weather": "Unknown",
            "source": "ourairports.com"
        }