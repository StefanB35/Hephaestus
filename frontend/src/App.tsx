import { useState, useRef, useEffect } from 'react'
import './App.css'

// Import icons and logos
import logoAndNameRight from './assets/logos/logo_and_name_rigth.svg'
import logo from './assets/logos/logo.svg'
import planeDeparture from './assets/icons/plane-departure.svg'
import planeInflight from './assets/icons/plane-inflight.svg'
import planeArrival from './assets/icons/plane-arrival.svg'
import sendIcon from './assets/icons/bouton d\'envoie.svg'
import restartIcon from './assets/icons/restart.svg'
import stopIcon from './assets/icons/stop.svg'
import copyIcon from './assets/icons/copie message.svg'

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  sources?: string[];
}

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const PLANE_ICONS = [planeDeparture, planeInflight, planeArrival];

function App() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      role: 'assistant',
      content: 'Bonjour ! Je suis l\'assistant Flight Finder. Comment puis-je vous aider avec vos recherches de vols aujourd\'hui ?',
      timestamp: new Date()
    }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [currentPlaneIcon, setCurrentPlaneIcon] = useState(0);
  const [showWelcome, setShowWelcome] = useState(true);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const abortControllerRef = useRef<AbortController | null>(null);

  // Animation des icônes d'avion lors du chargement
  useEffect(() => {
    if (!isLoading) return;

    const interval = setInterval(() => {
      setCurrentPlaneIcon(prev => (prev + 1) % PLANE_ICONS.length);
    }, 500);

    return () => clearInterval(interval);
  }, [isLoading]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleStop = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
      setIsLoading(false);
      
      const cancelMessage: Message = {
        id: (Date.now() + 3).toString(),
        role: 'assistant',
        content: '⚠️ Recherche annulée par l\'utilisateur.',
        timestamp: new Date()
      };
      
      setMessages(prev => [...prev, cancelMessage]);
    }
  };

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: input,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);
    
    // Créer un nouveau AbortController pour cette requête
    abortControllerRef.current = new AbortController();

    try {
      // Préparer l'historique pour l'API
      const conversationHistory = messages.map(msg => ({
        role: msg.role,
        content: msg.content
      }));

      // Faire la requête à l'API
      const response = await fetch(`${API_BASE_URL}/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: userMessage.content,
          conversation_history: conversationHistory
        }),
        signal: abortControllerRef.current.signal
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Erreur lors de la communication avec l\'API');
      }

      const data = await response.json();

      const assistantMessage: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: data.response,
        timestamp: new Date(),
        sources: data.sources || []
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      // Ne pas afficher d'erreur si c'est une annulation
      if (error instanceof Error && error.name === 'AbortError') {
        console.log('Requête annulée par l\'utilisateur');
        return;
      }
      
      console.error('Error sending message:', error);
      
      const errorMessage: Message = {
        id: (Date.now() + 2).toString(),
        role: 'assistant',
        content: `Erreur : ${error instanceof Error ? error.message : 'Impossible de communiquer avec l\'API'}. Vérifiez que le serveur backend est en cours d\'exécution.`,
        timestamp: new Date()
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
      abortControllerRef.current = null;
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleRestart = () => {
    setMessages([
      {
        id: '1',
        role: 'assistant',
        content: 'Bonjour ! Je suis l\'assistant Hephaestus Airport. Comment puis-je vous aider avec vos recherches de vols aujourd\'hui ?',
        timestamp: new Date()
      }
    ]);
    setInput('');
  };

  const copyMessage = (content: string) => {
    navigator.clipboard.writeText(content);
  };

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
  };

  const getSourceName = (url: string): string => {
    if (url.includes('google.com/travel/flights')) {
      // Extraire les infos de l'URL si possible
      const urlObj = new URL(url);
      return '🔍 Google Flights';
    }
    if (url.includes('skyscanner')) {
      // Extraire origine/destination de l'URL Skyscanner
      const match = url.match(/vols\/([^/]+)\/([^/]+)\/(\d{8})/);
      if (match) {
        const [, origin, dest, date] = match;
        const formattedDate = `${date.slice(6, 8)}/${date.slice(4, 6)}/${date.slice(0, 4)}`;
        return `✈️ Skyscanner - ${origin.toUpperCase()} → ${dest.toUpperCase()} (${formattedDate})`;
      }
      return '✈️ Skyscanner';
    }
    if (url.includes('kayak')) return '🚣 Kayak';
    if (url.includes('momondo')) return '🌍 Momondo';
    if (url.includes('google.com/search')) return '🔎 Google Search';
    if (url.includes('skypicker.com') || url.includes('kiwi')) {
      // Extraire les infos de Kiwi
      const match = url.match(/\/([A-Z]{3})\/([A-Z]{3})\/(\d{8})/);
      if (match) {
        const [, origin, dest, date] = match;
        const formattedDate = `${date.slice(6, 8)}/${date.slice(4, 6)}/${date.slice(0, 4)}`;
        return `🥝 Kiwi.com - ${origin} → ${dest} (${formattedDate})`;
      }
      return '🥝 Kiwi.com';
    }
    return '🔗 ' + new URL(url).hostname;
  };

  const formatMessageContent = (content: string): string => {
    // Détecter les patterns de liste et les convertir en HTML
    let formatted = content;

    // Séparer le contenu en lignes
    const lines = content.split('\n');
    const result: string[] = [];
    let inList = false;
    let listType: 'ul' | 'ol' | null = null;
    let listItems: string[] = [];

    const flushList = () => {
      if (listItems.length > 0 && listType) {
        const tag = listType;
        result.push(`<${tag}>${listItems.map(item => `<li>${item}</li>`).join('')}</${tag}>`);
        listItems = [];
        listType = null;
        inList = false;
      }
    };

    for (let i = 0; i < lines.length; i++) {
      const line = lines[i];
      const trimmed = line.trim();

      // Pattern pour liste à puces: "- " ou "• "
      const bulletMatch = trimmed.match(/^[\-•]\s+(.+)$/);
      if (bulletMatch) {
        if (!inList || listType !== 'ul') {
          flushList();
          listType = 'ul';
          inList = true;
        }
        listItems.push(bulletMatch[1]);
        continue;
      }

      // Pattern pour liste numérotée: "1. " ou "1) "
      const numberMatch = trimmed.match(/^\d+[\.\)]\s+(.+)$/);
      if (numberMatch) {
        if (!inList || listType !== 'ol') {
          flushList();
          listType = 'ol';
          inList = true;
        }
        listItems.push(numberMatch[1]);
        continue;
      }

      // Si on était dans une liste et qu'on rencontre une ligne normale
      if (inList && trimmed !== '') {
        flushList();
      }

      // Ajouter la ligne normale
      if (trimmed === '') {
        result.push('<br>');
      } else {
        result.push(line);
      }
    }

    // Flusher la dernière liste si nécessaire
    flushList();

    formatted = result.join('');

    // Pattern pour détecter les informations de vols et les mettre en valeur
    formatted = formatted.replace(/(✈️|🏢|📋|💰)\s*([^\n<]+)/g, '<strong>$1 $2</strong>');

    return formatted;
  };

  const handleSuggestionClick = (suggestion: string) => {
    setInput(suggestion);
    setShowWelcome(false);
  };

  const startChat = () => {
    setShowWelcome(false);
  };

  // Page d'accueil style Claude
  if (showWelcome) {
    return (
      <div className="app welcome-page">
        <div className="welcome-container">
          <img src={logo} alt="Flight Finder" className="welcome-logo-hero" />
          <h1 className="welcome-hero-title">Flight Finder</h1>
          <p className="welcome-hero-subtitle">Votre assistant intelligent pour la recherche de vols</p>
          
          <div className="welcome-suggestions">
            <button 
              className="welcome-suggestion-card"
              onClick={() => handleSuggestionClick('Trouve-moi un vol Paris - New York demain')}
            >
              <div className="suggestion-icon-wrap">✈️</div>
              <div className="suggestion-content">
                <h3>Rechercher un vol international</h3>
                <p>Trouvez des vols vers le monde entier</p>
              </div>
            </button>
            
            <button 
              className="welcome-suggestion-card"
              onClick={() => handleSuggestionClick('Quels sont les vols disponibles pour Londres ce week-end ?')}
            >
              <div className="suggestion-icon-wrap">🌍</div>
              <div className="suggestion-content">
                <h3>Vols pour le week-end</h3>
                <p>Planifiez votre escapade</p>
              </div>
            </button>
            
            <button 
              className="welcome-suggestion-card"
              onClick={() => handleSuggestionClick('Montre-moi les vols les moins chers pour Tokyo')}
            >
              <div className="suggestion-icon-wrap">💰</div>
              <div className="suggestion-content">
                <h3>Meilleurs prix</h3>
                <p>Comparez et économisez</p>
              </div>
            </button>
            
            <button 
              className="welcome-suggestion-card"
              onClick={() => handleSuggestionClick('Recherche un vol direct Marseille - Madrid')}
            >
              <div className="suggestion-icon-wrap">🎯</div>
              <div className="suggestion-content">
                <h3>Vols directs</h3>
                <p>Sans escale, plus rapide</p>
              </div>
            </button>
          </div>

          <div className="welcome-input-section">
            <div className="welcome-input-wrapper">
              <input
                type="text"
                className="welcome-input"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={(e) => {
                  if (e.key === 'Enter' && input.trim()) {
                    startChat();
                    handleSend();
                  }
                }}
                placeholder="Ou posez votre question ici..."
              />
              <button
                className="welcome-send-button"
                onClick={() => {
                  if (input.trim()) {
                    startChat();
                    handleSend();
                  }
                }}
                disabled={!input.trim()}
              >
                <img src={sendIcon} alt="Send" />
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Page de chat existante
  return (
    <div className="app">
      <header className="app-header">
        <div className="logo-container">
          <img 
            src={logoAndNameRight} 
            alt="Flight Finder" 
            className="app-logo" 
            onClick={() => window.location.reload()}
            style={{ cursor: 'pointer' }}
          />
        </div>
      </header>

      <main className="app-main">
        <div className="chat-container">
          <div className="chat-box">
            <div className="chat-header">
              <img src={logo} alt="Flight" className="chat-header-icon" />
              <h2>Assistant de Recherche de Vols</h2>
            </div>

            <div className="messages-container">
              {messages.map((message) => (
                <div key={message.id} className={`message ${message.role}`}>
                  <div className="message-avatar">
                    {message.role === 'user' ? 'U' : 'A'}
                  </div>
                  <div className="message-content">
                    <div dangerouslySetInnerHTML={{ __html: formatMessageContent(message.content) }} />
                    {message.role === 'assistant' && message.sources && message.sources.length > 0 && (
                      <div className="message-sources">
                        <p className="sources-title">🔗 Source :</p>
                        <ul className="sources-list">
                          {message.sources.map((source, index) => (
                            <li key={index}>
                              <a href={source} target="_blank" rel="noopener noreferrer">
                                {getSourceName(source)}
                              </a>
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                    <div className="message-time">{formatTime(message.timestamp)}</div>
                  </div>
                  {message.role === 'assistant' && (
                    <button
                      className="icon-button"
                      onClick={() => copyMessage(message.content)}
                      title="Copier le message"
                    >
                      <img src={copyIcon} alt="Copy" />
                    </button>
                  )}
                </div>
              ))}
              
              {isLoading && (
                <div className="message assistant">
                  <div className="message-avatar">A</div>
                  <div className="message-content">
                    <div className="loading-message">
                      <img src={PLANE_ICONS[currentPlaneIcon]} alt="Loading" className="loading-plane-icon" />
                    </div>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>

            <div className="chat-input-container">
              <div className="chat-input-wrapper">
                <textarea
                  className="chat-textarea"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Posez votre question sur les vols... (ex: Vols Paris - New York demain)"
                  disabled={isLoading}
                />
                <div className="chat-actions">
                  <button
                    className="icon-button"
                    onClick={handleRestart}
                    title="Recommencer"
                    disabled={isLoading}
                  >
                    <img src={restartIcon} alt="Restart" />
                  </button>
                  {isLoading ? (
                    <button
                      className="stop-button"
                      onClick={handleStop}
                      title="Arrêter la recherche"
                    >
                      <img src={stopIcon} alt="Stop" />
                    </button>
                  ) : (
                    <button
                      className="send-button"
                      onClick={handleSend}
                      disabled={!input.trim()}
                      title="Envoyer"
                    >
                      <img src={sendIcon} alt="Send" />
                    </button>
                  )}
                </div>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}

export default App
