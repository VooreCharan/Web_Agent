import React, { useState, useEffect } from 'react';
import axios from 'axios';
import Sidebar from './components/Dashboard/Sidebar';
import ChatInterface from './components/Chat/ChatInterface';
import JobDashboard from './components/Dashboard/JobDashboard';
import ProductDashboard from './components/Dashboard/ProductDashboard';
import EventDashboard from './components/Dashboard/EventDashboard';
import { PanelLeftClose, Menu, Sparkles, LogOut, Moon } from 'lucide-react';

export default function App() {
  const [threads, setThreads] = useState([]);
  const [activeThreadId, setActiveThreadId] = useState(null);
  const [messages, setMessages] = useState([]);
  
  // View states
  const [currentView, setCurrentView] = useState('chat'); // 'chat' | 'jobs' | 'products' | 'events'
  const [sidebarOpen, setSidebarOpen] = useState(true);

  // Saved / bookmarked actions
  const [savedJobs, setSavedJobs] = useState([]);
  const [savedProducts, setSavedProducts] = useState([]);
  const [savedEvents, setSavedEvents] = useState([]);

  // Loading states
  const [isLoading, setIsLoading] = useState(false);
  const [loadingMessage, setLoadingMessage] = useState('');

  // Fetch all threads on startup
  useEffect(() => {
    fetchThreads();
  }, []);

  // Fetch messages when active thread changes
  useEffect(() => {
    if (activeThreadId) {
      fetchConversation(activeThreadId);
    } else {
      setMessages([]);
    }
  }, [activeThreadId]);

  const fetchThreads = async () => {
    try {
      const res = await axios.get('http://localhost:8000/api/history');
      setThreads(res.data);
      if (res.data.length > 0 && !activeThreadId) {
        setActiveThreadId(res.data[0].id);
      }
    } catch (err) {
      console.error("Failed to load threads:", err);
    }
  };

  const fetchConversation = async (threadId) => {
    try {
      const res = await axios.get(`http://localhost:8000/api/history/${threadId}`);
      setMessages(res.data.messages);
    } catch (err) {
      console.error("Failed to load conversation details:", err);
    }
  };

  // SSE Stream implementation for real-time progression updates
  const handleSendMessage = async (text) => {
    setIsLoading(true);
    setLoadingMessage('Initializing search agent...');
    setCurrentView('chat');

    // Optimistically update UI with user message
    const tempUserMsgId = 'temp-user-' + Date.now();
    const newUserMessage = {
      id: tempUserMsgId,
      role: 'user',
      content: text,
      created_at: new Date().toISOString()
    };
    setMessages(prev => [...prev, newUserMessage]);

    try {
      const response = await fetch('http://localhost:8000/api/chat/stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: text,
          conversation_id: activeThreadId
        })
      });

      if (!response.ok) {
        throw new Error('Streaming failed');
      }

      const reader = response.body.getReader();
      const decoder = new TextDecoder('utf-8');
      let buffer = '';

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        
        // Save the last incomplete line back to the buffer
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const dataStr = line.slice(6).trim();
            if (!dataStr) continue;

            try {
              const parsed = JSON.parse(dataStr);
              if (parsed.event === 'progress') {
                setLoadingMessage(parsed.message);
              } else if (parsed.event === 'complete') {
                const payload = parsed.data;
                setActiveThreadId(payload.conversation_id);
                // Refresh threads list to update sidebar titles
                fetchThreads();
                // Refresh messages using the active thread
                fetchConversation(payload.conversation_id);
                setIsLoading(false);
              } else if (parsed.event === 'error') {
                throw new Error(parsed.message);
              }
            } catch (err) {
              console.error('Error parsing SSE event:', err);
            }
          }
        }
      }
    } catch (err) {
      console.error("Agent chat failed:", err);
      // Remove temporary message and present error bubble
      setMessages(prev => prev.filter(m => m.id !== tempUserMsgId));
      const errorMsg = {
        id: 'error-' + Date.now(),
        role: 'assistant',
        content: `### Network Error\nUnable to reach the backend service. Make sure your FastAPI backend is running locally on port 8000.`,
        created_at: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMsg]);
      setIsLoading(false);
    }
  };

  const handleNewThread = () => {
    setActiveThreadId(null);
    setMessages([]);
    setCurrentView('chat');
  };

  // Bookmark toggling helpers
  const handleSaveJob = (job) => {
    setSavedJobs(prev => {
      const exists = prev.some(j => j.id === job.id);
      if (exists) return prev.filter(j => j.id !== job.id);
      return [...prev, job];
    });
  };

  const handleSaveProduct = (prod) => {
    setSavedProducts(prev => {
      const exists = prev.some(p => p.product_name === prod.product_name);
      if (exists) return prev.filter(p => p.product_name !== prod.product_name);
      return [...prev, prod];
    });
  };

  const handleSaveEvent = (evt) => {
    setSavedEvents(prev => {
      const exists = prev.some(e => e.event_name === evt.event_name);
      if (exists) return prev.filter(e => e.event_name !== evt.event_name);
      return [...prev, evt];
    });
  };

  return (
    <div className="flex h-screen bg-[#0b0c10] text-[#c5c6c7] overflow-hidden font-sans select-none">
      {/* Sidebar Section */}
      {sidebarOpen && (
        <Sidebar 
          threads={threads}
          activeThreadId={activeThreadId}
          onSelectThread={setActiveThreadId}
          onNewThread={handleNewThread}
          savedJobs={savedJobs}
          savedProducts={savedProducts}
          savedEvents={savedEvents}
          onSelectView={setCurrentView}
          currentView={currentView}
        />
      )}

      {/* Main Panel */}
      <div className="flex-1 flex flex-col min-w-0 bg-[#0f111a]/40 relative">
        {/* Top Header bar */}
        <header className="h-14 border-b border-slate-900 px-6 flex items-center justify-between glass-panel">
          <div className="flex items-center gap-3">
            <button 
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className="p-1.5 rounded-lg border border-slate-800 hover:border-slate-700 bg-slate-900/40 text-slate-400 hover:text-white transition-all cursor-pointer"
            >
              {sidebarOpen ? <PanelLeftClose size={14} /> : <Menu size={14} />}
            </button>
            <div className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-ping"></span>
              <span className="text-xs font-mono font-semibold text-slate-400">Agent Status: Ready</span>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <div className="flex items-center gap-1 bg-purple-500/10 border border-purple-500/20 px-2.5 py-1 rounded-lg">
              <Sparkles size={11} className="text-purple-400" />
              <span className="text-[10px] font-bold font-mono text-purple-400">Gemini 1.5 Enabled</span>
            </div>
            <div className="w-8 h-8 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center">
              <span className="text-xs font-bold text-slate-300">U</span>
            </div>
          </div>
        </header>

        {/* View Routing Body */}
        <main className="flex-1 overflow-hidden">
          {currentView === 'chat' && (
            <ChatInterface 
              messages={messages}
              onSendMessage={handleSendMessage}
              isLoading={isLoading}
              loadingMessage={loadingMessage}
              onSaveJob={handleSaveJob}
              onSaveProduct={handleSaveProduct}
              onSaveEvent={handleSaveEvent}
              savedJobIds={savedJobs.map(j => j.id)}
              savedProductIds={savedProducts.map(p => p.product_name)}
              savedEventNames={savedEvents.map(e => e.event_name)}
            />
          )}

          {currentView === 'jobs' && (
            <div className="p-6 h-full overflow-y-auto max-w-5xl mx-auto">
              <JobDashboard 
                jobs={savedJobs} 
                onSaveJob={handleSaveJob}
                savedJobIds={savedJobs.map(j => j.id)}
              />
            </div>
          )}

          {currentView === 'products' && (
            <div className="p-6 h-full overflow-y-auto max-w-5xl mx-auto">
              <ProductDashboard 
                products={savedProducts} 
                onSaveProduct={handleSaveProduct}
                savedProductIds={savedProducts.map(p => p.product_name)}
              />
            </div>
          )}

          {currentView === 'events' && (
            <div className="p-6 h-full overflow-y-auto max-w-5xl mx-auto">
              <EventDashboard 
                events={savedEvents} 
                onSaveEvent={handleSaveEvent}
                savedEventNames={savedEvents.map(e => e.event_name)}
              />
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
