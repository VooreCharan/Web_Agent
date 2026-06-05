import React, { useState } from 'react';
import { ShoppingBag, Star, ArrowUpRight, CheckCircle2, AlertTriangle, Scale } from 'lucide-react';

export default function ProductDashboard({ products, onSaveProduct, savedProductIds = [] }) {
  const [compareList, setCompareList] = useState([]);

  const handleToggleCompare = (product) => {
    if (compareList.some(p => p.product_name === product.product_name)) {
      setCompareList(compareList.filter(p => p.product_name !== product.product_name));
    } else {
      if (compareList.length >= 3) return; // Max 3 items
      setCompareList([...compareList, product]);
    }
  };

  if (!products || products.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center p-12 text-slate-400">
        <ShoppingBag size={40} className="text-slate-600 mb-3" />
        <p className="text-sm">No products found. Ask the agent to find products or keyboards!</p>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-slide-in">
      <div className="flex items-center justify-between border-b border-slate-800 pb-3">
        <h2 className="text-xl font-bold font-heading text-white flex items-center gap-2">
          <ShoppingBag size={20} className="text-purple-400" />
          Discovered Products & Gear
        </h2>
        <span className="text-xs text-slate-400">{products.length} Products Found</span>
      </div>

      {/* Comparison Drawer */}
      {compareList.length > 0 && (
        <div className="p-4 rounded-xl bg-purple-950/20 border border-purple-500/20 animate-scale-in">
          <div className="flex items-center justify-between mb-3 border-b border-purple-500/10 pb-2">
            <h3 className="text-xs font-semibold text-purple-300 uppercase font-mono flex items-center gap-1.5">
              <Scale size={13} /> Product Comparison ({compareList.length}/3 selected)
            </h3>
            <button 
              onClick={() => setCompareList([])}
              className="text-[10px] text-purple-400 hover:text-purple-200 cursor-pointer"
            >
              Clear Comparison
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            {compareList.map((prod, i) => (
              <div key={i} className="p-3 bg-slate-900 border border-slate-800 rounded-lg text-xs flex flex-col justify-between">
                <div>
                  <h4 className="font-bold text-white mb-1">{prod.product_name}</h4>
                  <div className="flex justify-between items-center text-[10px] text-slate-400 mb-2">
                    <span>{prod.price}</span>
                    <span className="flex items-center gap-0.5 text-amber-400"><Star size={10} fill="currentColor" /> {prod.rating}</span>
                  </div>
                  
                  {/* Pros & Cons list in Compare */}
                  <div className="space-y-1 mt-2">
                    <span className="text-[9px] uppercase font-mono text-emerald-400 block">Pros:</span>
                    {prod.pros.slice(0, 2).map((p, j) => (
                      <span key={j} className="text-[10px] text-slate-300 block truncate">• {p}</span>
                    ))}
                  </div>
                </div>

                <a 
                  href={prod.buy_url} 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="mt-3 text-center text-[10px] bg-purple-600 hover:bg-purple-700 text-white font-bold py-1.5 px-2 rounded block"
                >
                  View Details
                </a>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Products Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {products.map((prod, index) => {
          const isSaved = savedProductIds.includes(prod.product_name);
          const isComparing = compareList.some(p => p.product_name === prod.product_name);

          return (
            <div 
              key={index} 
              className="p-5 rounded-2xl bg-slate-900/40 border border-slate-800 hover:border-purple-500/30 transition-all duration-300 flex flex-col justify-between glass-card"
            >
              <div>
                {/* Header */}
                <div className="flex items-start justify-between mb-2">
                  <div>
                    <h3 className="text-base font-bold text-white font-heading leading-tight">{prod.product_name}</h3>
                    <span className="text-[10px] text-slate-400 font-mono">Found via {prod.source}</span>
                  </div>
                  <div className="flex flex-col items-end gap-1">
                    <span className="text-base font-extrabold text-emerald-400">{prod.price}</span>
                    <span className="flex items-center gap-0.5 text-xs text-amber-400 font-semibold">
                      <Star size={12} fill="currentColor" /> {prod.rating}
                    </span>
                  </div>
                </div>

                {/* Pros and Cons */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 my-4">
                  {/* Pros */}
                  <div className="bg-emerald-500/5 border border-emerald-500/10 p-2.5 rounded-lg">
                    <span className="text-[10px] uppercase font-mono font-bold text-emerald-400 flex items-center gap-1 mb-1">
                      <CheckCircle2 size={10} /> Pros
                    </span>
                    <ul className="text-[11px] text-slate-300 space-y-1">
                      {prod.pros && prod.pros.slice(0, 3).map((p, i) => (
                        <li key={i} className="line-clamp-2">• {p}</li>
                      ))}
                    </ul>
                  </div>

                  {/* Cons */}
                  <div className="bg-rose-500/5 border border-rose-500/10 p-2.5 rounded-lg">
                    <span className="text-[10px] uppercase font-mono font-bold text-rose-400 flex items-center gap-1 mb-1">
                      <AlertTriangle size={10} /> Cons
                    </span>
                    <ul className="text-[11px] text-slate-300 space-y-1">
                      {prod.cons && prod.cons.slice(0, 3).map((c, i) => (
                        <li key={i} className="line-clamp-2">• {c}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              </div>

              {/* Actions */}
              <div className="flex gap-2 border-t border-slate-800/60 pt-3 mt-2">
                <a 
                  href={prod.buy_url} 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="flex-1 flex items-center justify-center gap-1.5 text-xs font-semibold bg-purple-600 hover:bg-purple-700 text-white py-2 px-3 rounded-lg transition-colors cursor-pointer"
                >
                  Buy Product <ArrowUpRight size={13} />
                </a>

                <button
                  onClick={() => handleToggleCompare(prod)}
                  className={`px-3 py-2 rounded-lg text-xs font-semibold border transition-all cursor-pointer ${
                    isComparing 
                      ? 'border-purple-500 bg-purple-500/20 text-purple-300 hover:bg-purple-500/35' 
                      : 'border-slate-700 hover:border-slate-600 bg-slate-800/40 text-slate-200 hover:bg-slate-800/80'
                  }`}
                >
                  {isComparing ? 'Comparing' : 'Compare'}
                </button>

                <button
                  onClick={() => onSaveProduct(prod)}
                  className={`px-3 py-2 rounded-lg text-xs font-semibold border transition-all cursor-pointer ${
                    isSaved 
                      ? 'border-emerald-500/20 bg-emerald-500/10 text-emerald-400' 
                      : 'border-slate-700 hover:border-slate-600 bg-slate-800/40 text-slate-200'
                  }`}
                >
                  {isSaved ? 'Saved' : 'Save'}
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
