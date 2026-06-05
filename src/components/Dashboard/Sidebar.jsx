import React from 'react';
import { Plus, MessageSquare, Briefcase, ShoppingBag, Calendar, Bookmark, FolderHeart } from 'lucide-react';

export default function Sidebar({
  threads = [],
  activeThreadId,
  onSelectThread,
  onNewThread,
  savedJobs = [],
  savedProducts = [],
  savedEvents = [],
  onSelectView, // 'chat' | 'jobs' | 'products' | 'events'
  currentView
}) {
  return (
    <div className="w-72 bg-slate-950/80 border-r border-slate-900 flex flex-col h-full glass-panel">
      {/* Brand Header */}
      <div className="p-5 border-b border-slate-900 flex items-center gap-2">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-purple-600 to-cyan-400 flex items-center justify-center glow-purple">
          <FolderHeart size={16} className="text-white" />
        </div>
        <div>
          <h1 className="text-base font-extrabold text-white leading-none font-heading tracking-wide">
            CRAWL<span className="text-purple-400">AGENT</span>
          </h1>
          <span className="text-[10px] text-cyan-400 font-mono">v1.2.6 AI Search</span>
        </div>
      </div>

      {/* New Chat Button */}
      <div className="p-4">
        <button
          onClick={onNewThread}
          className="w-full flex items-center justify-center gap-2 bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700 text-white font-semibold py-2 px-4 rounded-xl transition-all duration-300 shadow-lg hover:shadow-purple-500/20 active:scale-95 cursor-pointer"
        >
          <Plus size={16} /> New Agent Search
        </button>
      </div>

      {/* Navigation Views */}
      <div className="px-3 py-2 space-y-1">
        <span className="px-3 py-1 text-[10px] font-bold text-slate-500 uppercase tracking-widest block font-mono">Navigation</span>
        
        <button
          onClick={() => onSelectView('chat')}
          className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-xs font-semibold transition-all cursor-pointer ${
            currentView === 'chat' 
              ? 'bg-slate-900 text-purple-400 border border-slate-800' 
              : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/50'
          }`}
        >
          <MessageSquare size={14} className={currentView === 'chat' ? 'text-purple-400' : 'text-slate-400'} />
          <span>Agent Assistant Chat</span>
        </button>
      </div>

      {/* Past Threads Section */}
      <div className="flex-1 overflow-y-auto px-3 py-4 space-y-4 border-t border-slate-900/60">
        <div>
          <span className="px-3 py-1 text-[10px] font-bold text-slate-500 uppercase tracking-widest block font-mono">Recent Searches</span>
          <div className="mt-2 space-y-1 max-h-[200px] overflow-y-auto pr-1">
            {threads.length === 0 ? (
              <div className="px-3 py-2 text-[11px] text-slate-600 italic">No search threads.</div>
            ) : (
              threads.map((thread) => (
                <button
                  key={thread.id}
                  onClick={() => {
                    onSelectThread(thread.id);
                    onSelectView('chat');
                  }}
                  className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-xs transition-all text-left truncate group cursor-pointer ${
                    activeThreadId === thread.id && currentView === 'chat'
                      ? 'bg-slate-900 text-slate-100 border border-slate-800/80 font-medium'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/30'
                  }`}
                >
                  <MessageSquare size={13} className="text-slate-500 flex-shrink-0 group-hover:text-purple-400 transition-colors" />
                  <span className="truncate flex-1">{thread.title}</span>
                </button>
              ))
            )}
          </div>
        </div>

        {/* Bookmarked/Saved Actions */}
        <div className="border-t border-slate-900/60 pt-4">
          <span className="px-3 py-1 text-[10px] font-bold text-slate-500 uppercase tracking-widest block font-mono flex items-center gap-1">
            <Bookmark size={10} className="text-cyan-400" /> Bookmarked
          </span>
          <div className="mt-2 space-y-1">
            {/* Jobs view toggle */}
            <button
              onClick={() => onSelectView('jobs')}
              className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-xs transition-all cursor-pointer ${
                currentView === 'jobs' 
                  ? 'bg-slate-900 text-purple-400 border border-slate-800' 
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/30'
              }`}
            >
              <div className="flex items-center gap-2.5">
                <Briefcase size={13} className="text-slate-500" />
                <span>Saved Jobs</span>
              </div>
              <span className="text-[10px] font-bold font-mono bg-purple-500/10 border border-purple-500/20 px-1.5 py-0.5 rounded text-purple-400">
                {savedJobs.length}
              </span>
            </button>

            {/* Products view toggle */}
            <button
              onClick={() => onSelectView('products')}
              className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-xs transition-all cursor-pointer ${
                currentView === 'products' 
                  ? 'bg-slate-900 text-purple-400 border border-slate-800' 
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/30'
              }`}
            >
              <div className="flex items-center gap-2.5">
                <ShoppingBag size={13} className="text-slate-500" />
                <span>Saved Products</span>
              </div>
              <span className="text-[10px] font-bold font-mono bg-purple-500/10 border border-purple-500/20 px-1.5 py-0.5 rounded text-purple-400">
                {savedProducts.length}
              </span>
            </button>

            {/* Events view toggle */}
            <button
              onClick={() => onSelectView('events')}
              className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-xs transition-all cursor-pointer ${
                currentView === 'events' 
                  ? 'bg-slate-900 text-purple-400 border border-slate-800' 
                  : 'text-slate-400 hover:text-slate-200 hover:bg-slate-900/30'
              }`}
            >
              <div className="flex items-center gap-2.5">
                <Calendar size={13} className="text-slate-500" />
                <span>Saved Events</span>
              </div>
              <span className="text-[10px] font-bold font-mono bg-purple-500/10 border border-purple-500/20 px-1.5 py-0.5 rounded text-purple-400">
                {savedEvents.length}
              </span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
