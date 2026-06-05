import React from 'react';
import SourceCard from './SourceCard';
import JobDashboard from '../Dashboard/JobDashboard';
import ProductDashboard from '../Dashboard/ProductDashboard';
import EventDashboard from '../Dashboard/EventDashboard';
import { User, ShieldAlert, Cpu } from 'lucide-react';

export default function MessageBubble({
  message,
  onSaveJob,
  onSaveProduct,
  onSaveEvent,
  savedJobIds = [],
  savedProductIds = [],
  savedEventNames = []
}) {
  const isUser = message.role === 'user';

  // Basic regex-based markdown parser to handle bold, lists, and headers without extra NPM dependencies
  const renderMarkdown = (text) => {
    if (!text) return '';
    
    let html = text
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");

    // Replace headers
    html = html.replace(/^### (.*$)/gim, '<h3 class="text-sm font-bold text-purple-400 font-heading mt-3 mb-1.5">$1</h3>');
    html = html.replace(/^## (.*$)/gim, '<h2 class="text-base font-bold text-white font-heading mt-4 mb-2 border-b border-slate-800 pb-1">$1</h2>');
    html = html.replace(/^# (.*$)/gim, '<h1 class="text-lg font-extrabold text-white font-heading mt-4 mb-2">$1</h1>');
    
    // Replace bold
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    
    // Replace inline citations [1], [2], etc.
    html = html.replace(/\[([0-9]+)\]/g, '<span class="inline-flex items-center justify-center w-4 h-4 text-[9px] font-bold font-mono text-purple-400 bg-purple-500/15 border border-purple-500/30 rounded ml-0.5 cursor-help" title="Citation Source $1">$1</span>');

    // Replace bullet points
    html = html.replace(/^\- (.*$)/gim, '<li class="ml-4 list-disc text-slate-300 text-xs my-0.5">$1</li>');

    // Split paragraphs
    const paragraphs = html.split('\n');
    return paragraphs.map((para, i) => {
      if (para.trim().startsWith('<li') || para.trim().startsWith('<h') || para.trim().startsWith('<ul') || !para.trim()) {
        return <div key={i} dangerouslySetInnerHTML={{ __html: para }} />;
      }
      return <p key={i} className="text-xs text-slate-300 leading-relaxed my-2" dangerouslySetInnerHTML={{ __html: para }} />;
    });
  };

  return (
    <div className={`flex w-full gap-4 max-w-4xl ${isUser ? 'justify-end ml-auto' : 'mr-auto'}`}>
      {/* Avatar Icons */}
      {!isUser && (
        <div className="w-8 h-8 rounded-xl bg-purple-600/20 border border-purple-500/30 flex items-center justify-center flex-shrink-0 animate-pulse-glow">
          <Cpu size={15} className="text-purple-400" />
        </div>
      )}

      {/* Message Box */}
      <div 
        className={`rounded-2xl p-4 border max-w-3xl ${
          isUser 
            ? 'bg-gradient-to-br from-purple-600 to-indigo-600 border-purple-500/20 text-white shadow-lg shadow-purple-950/20' 
            : 'bg-slate-900/50 border-slate-800/80 text-slate-100 glass-card'
        }`}
      >
        {/* Intent Badge */}
        {!isUser && message.intent && (
          <div className="flex items-center gap-1.5 mb-2.5">
            <span className="text-[9px] font-mono font-bold tracking-wider uppercase bg-purple-500/10 text-purple-400 border border-purple-500/20 px-2 py-0.5 rounded-full">
              Intent: {message.intent.replace('_', ' ')}
            </span>
            {message.actionable && (
              <span className="text-[9px] font-mono font-bold tracking-wider uppercase bg-cyan-500/10 text-cyan-400 border border-cyan-500/20 px-2 py-0.5 rounded-full">
                Action Available
              </span>
            )}
          </div>
        )}

        {/* Content */}
        <div className="prose-markdown select-text">
          {isUser ? (
            <p className="text-xs font-medium leading-relaxed">{message.content}</p>
          ) : (
            renderMarkdown(message.content)
          )}
        </div>

        {/* References/Sources List */}
        {!isUser && message.sources && message.sources.length > 0 && (
          <div className="mt-4 pt-3 border-t border-slate-800/80">
            <span className="text-[10px] font-mono text-slate-500 uppercase tracking-widest block mb-2">
              Verified Source Citations
            </span>
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2">
              {message.sources.map((src, i) => (
                <SourceCard key={i} source={src} index={i} />
              ))}
            </div>
          </div>
        )}

        {/* Action Dashboards Contextual Insertion */}
        {!isUser && message.actionable && message.actions && message.actions.length > 0 && (
          <div className="mt-5 pt-4 border-t border-slate-800">
            {message.action_type === 'job' && (
              <JobDashboard 
                jobs={message.actions} 
                onSaveJob={onSaveJob} 
                savedJobIds={savedJobIds} 
              />
            )}
            {message.action_type === 'product' && (
              <ProductDashboard 
                products={message.actions.map(a => a.action_data)} 
                onSaveProduct={onSaveProduct} 
                savedProductIds={savedProductIds} 
              />
            )}
            {message.action_type === 'event' && (
              <EventDashboard 
                events={message.actions.map(a => a.action_data)} 
                onSaveEvent={onSaveEvent} 
                savedEventNames={savedEventNames} 
              />
            )}
          </div>
        )}
      </div>

      {isUser && (
        <div className="w-8 h-8 rounded-xl bg-slate-800 border border-slate-700 flex items-center justify-center flex-shrink-0">
          <User size={15} className="text-slate-400" />
        </div>
      )}
    </div>
  );
}
