import React from 'react';

export default function Loader({ message }) {
  return (
    <div className="flex flex-col items-center justify-center p-8 my-6 bg-slate-900/40 rounded-2xl border border-purple-500/20 glass-card animate-pulse-glow max-w-2xl mx-auto">
      {/* Animated Spinner with Gradient border */}
      <div className="relative w-16 h-16 mb-4">
        <div className="absolute inset-0 rounded-full border-4 border-purple-500/10"></div>
        <div className="absolute inset-0 rounded-full border-4 border-t-purple-500 border-r-cyan-400 animate-spin"></div>
      </div>
      
      {/* Loading Steps Info */}
      <h3 className="text-lg font-medium text-white mb-2 font-heading">Agent Working</h3>
      <p className="text-sm text-cyan-400 text-center animate-pulse">{message || 'Processing query...'}</p>
      
      {/* Visual Subtitle indicating background task execution */}
      <div className="mt-4 flex gap-1 justify-center items-center">
        <span className="w-1.5 h-1.5 rounded-full bg-purple-500 animate-bounce" style={{ animationDelay: '0ms' }}></span>
        <span className="w-1.5 h-1.5 rounded-full bg-cyan-400 animate-bounce" style={{ animationDelay: '150ms' }}></span>
        <span className="w-1.5 h-1.5 rounded-full bg-indigo-500 animate-bounce" style={{ animationDelay: '300ms' }}></span>
      </div>
    </div>
  );
}
