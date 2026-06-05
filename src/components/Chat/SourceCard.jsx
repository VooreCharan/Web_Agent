import React from 'react';
import { ExternalLink, Globe } from 'lucide-react';

export default function SourceCard({ source, index }) {
  const relevanceColor = 
    source.relevance >= 85 ? 'text-emerald-400 bg-emerald-500/10 border-emerald-500/20' :
    source.relevance >= 70 ? 'text-cyan-400 bg-cyan-500/10 border-cyan-500/20' :
    'text-amber-400 bg-amber-500/10 border-amber-500/20';

  return (
    <a 
      href={source.url} 
      target="_blank" 
      rel="noopener noreferrer"
      className="flex flex-col p-3 rounded-xl bg-slate-900/40 border border-slate-800 hover:border-purple-500/40 transition-all duration-300 hover:scale-[1.02] cursor-pointer group glass-card"
    >
      <div className="flex items-center justify-between mb-2">
        <span className="text-[11px] font-mono text-purple-400 font-semibold bg-purple-500/10 px-2 py-0.5 rounded-md">
          Source [{index + 1}]
        </span>
        <span className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded border ${relevanceColor}`}>
          {source.relevance}% Match
        </span>
      </div>

      <h4 className="text-xs font-semibold text-slate-100 line-clamp-2 mb-1 group-hover:text-purple-400 transition-colors">
        {source.title || 'Untitled Source'}
      </h4>

      <div className="flex items-center text-[10px] text-slate-400 mt-auto pt-2 gap-1.5 border-t border-slate-800/60">
        <Globe size={11} className="text-cyan-400" />
        <span className="truncate max-w-[120px]">{source.domain}</span>
        <ExternalLink size={10} className="ml-auto opacity-0 group-hover:opacity-100 transition-opacity text-slate-400" />
      </div>
    </a>
  );
}
