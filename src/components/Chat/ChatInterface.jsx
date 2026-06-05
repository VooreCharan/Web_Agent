import React, { useState, useRef, useEffect } from 'react';
import MessageBubble from './MessageBubble';
import Loader from '../Shared/Loader';
import { Send, Sparkles, MessageSquareDashed } from 'lucide-react';

const SUGGESTIONS = [
  "Find remote Python developer jobs posted this week",
  "Compare React and Angular framework details",
  "Best budget mechanical keyboards under $100 in 2026",
  "Find upcoming AI conferences near Bangalore"
];

export default function ChatInterface({
  messages = [],
  onSendMessage,
  isLoading,
  loadingMessage,
  onSaveJob,
  onSaveProduct,
  onSaveEvent,
  savedJobIds = [],
  savedProductIds = [],
  savedEventNames = []
}) {
  const [input, setInput] = useState('');
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading, loadingMessage]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;
    onSendMessage(input);
    setInput('');
  };

  const handleSuggestionClick = (suggestion) => {
    if (isLoading) return;
    onSendMessage(suggestion);
  };

  return (
    <div className="flex flex-col h-full bg-slate-950/20">
      {/* Scrollable messages panel */}
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {messages.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center max-w-xl mx-auto py-12">
            <div className="w-12 h-12 rounded-2xl bg-purple-500/10 border border-purple-500/20 flex items-center justify-center mb-4 animate-bounce">
              <Sparkles size={20} className="text-purple-400" />
            </div>
            
            <h2 className="text-lg font-bold text-white mb-2 font-heading">
              Agent Search Assistant
            </h2>
            <p className="text-xs text-slate-400 mb-6 max-w-sm">
              Ask any informational query or command me to crawl jobs, keyboards, and upcoming event registrations!
            </p>

            {/* Suggestions cards */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 w-full">
              {SUGGESTIONS.map((sug, i) => (
                <button
                  key={i}
                  onClick={() => handleSuggestionClick(sug)}
                  className="p-3 text-left rounded-xl bg-slate-900/40 border border-slate-800 hover:border-purple-500/30 text-xs text-slate-300 transition-all duration-300 hover:bg-slate-900/80 cursor-pointer font-medium"
                >
                  {sug}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="space-y-6">
            {messages.map((msg) => (
              <MessageBubble 
                key={msg.id} 
                message={msg}
                onSaveJob={onSaveJob}
                onSaveProduct={onSaveProduct}
                onSaveEvent={onSaveEvent}
                savedJobIds={savedJobIds}
                savedProductIds={savedProductIds}
                savedEventNames={savedEventNames}
              />
            ))}
          </div>
        )}

        {/* Loading Indicator */}
        {isLoading && <Loader message={loadingMessage} />}
        
        <div ref={messagesEndRef} />
      </div>

      {/* Input query field */}
      <div className="p-4 border-t border-slate-900 bg-slate-950/40 backdrop-blur-md">
        <form onSubmit={handleSubmit} className="flex gap-2 max-w-4xl mx-auto relative">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={isLoading}
            placeholder={isLoading ? "Agent working..." : "Ask the agent (e.g. Find remote developer jobs in tech startups)..."}
            className="flex-1 text-xs bg-slate-900/90 border border-slate-800 rounded-xl px-4 py-3 text-white focus:outline-none focus:border-purple-500 placeholder-slate-600 disabled:opacity-55 pr-12"
          />
          <button
            type="submit"
            disabled={isLoading || !input.trim()}
            className="absolute right-2 top-2 p-1.5 rounded-lg bg-gradient-to-r from-purple-600 to-indigo-600 text-white disabled:opacity-40 transition-all cursor-pointer hover:shadow-purple-500/20 active:scale-95"
          >
            <Send size={14} />
          </button>
        </form>
        <div className="max-w-4xl mx-auto flex items-center gap-1.5 mt-2 justify-center text-[10px] text-slate-500 font-mono">
          <MessageSquareDashed size={10} className="text-purple-400" />
          <span>Conversational memory active. Follow-up instructions (e.g. "show startup jobs") are supported.</span>
        </div>
      </div>
    </div>
  );
}
