import React from 'react';
import { Calendar, MapPin, Info, ExternalLink, CalendarPlus, CheckCircle } from 'lucide-react';

export default function EventDashboard({ events, onSaveEvent, savedEventNames = [] }) {
  
  const handleAddToCalendar = (evt) => {
    // Generate simple Google Calendar template link
    const title = encodeURIComponent(evt.event_name);
    const details = encodeURIComponent(evt.details || 'Discovered via Intelligent Web Agent.');
    const location = encodeURIComponent(evt.location);
    // Standard format for dates: YYYYMMDDTHHMMSSZ/YYYYMMDDTHHMMSSZ
    // Since dates are descriptive (e.g. "June 24-26, 2026"), we default to a placeholder window or prompt
    const dates = "20260624T090000Z/20260626T180000Z";
    
    const calUrl = `https://calendar.google.com/calendar/render?action=TEMPLATE&text=${title}&dates=${dates}&details=${details}&location=${location}`;
    window.open(calUrl, '_blank');
  };

  if (!events || events.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center p-12 text-slate-400">
        <Calendar size={40} className="text-slate-600 mb-3" />
        <p className="text-sm">No events found. Try asking about conferences or meetups!</p>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-slide-in">
      <div className="flex items-center justify-between border-b border-slate-800 pb-3">
        <h2 className="text-xl font-bold font-heading text-white flex items-center gap-2">
          <Calendar size={20} className="text-purple-400" />
          Discovered Events & Conferences
        </h2>
        <span className="text-xs text-slate-400">{events.length} Events Detected</span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {events.map((evt, idx) => {
          const isSaved = savedEventNames.includes(evt.event_name);

          return (
            <div 
              key={idx} 
              className="p-5 rounded-2xl bg-slate-900/40 border border-slate-800 hover:border-purple-500/30 transition-all duration-300 flex flex-col justify-between glass-card"
            >
              <div>
                {/* Header */}
                <div className="flex items-start justify-between mb-3">
                  <h3 className="text-base font-bold text-white font-heading leading-tight">{evt.event_name}</h3>
                  {isSaved && (
                    <span className="text-[10px] font-mono text-emerald-400 bg-emerald-500/10 px-2.5 py-0.5 rounded border border-emerald-500/20 flex items-center gap-1">
                      <CheckCircle size={10} /> Saved
                    </span>
                  )}
                </div>

                {/* Details */}
                <div className="space-y-2 text-xs text-slate-300 mb-4 bg-slate-950/20 p-3 rounded-lg border border-slate-800/40">
                  <div className="flex items-center gap-2">
                    <Calendar size={13} className="text-purple-400" />
                    <span className="font-semibold text-slate-200">{evt.date}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <MapPin size={13} className="text-cyan-400" />
                    <span>{evt.location}</span>
                  </div>
                  <div className="flex items-start gap-2 pt-2 border-t border-slate-800/40 mt-1">
                    <Info size={13} className="text-slate-500 mt-0.5 flex-shrink-0" />
                    <p className="text-slate-400 leading-normal">{evt.details}</p>
                  </div>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex gap-2 pt-2">
                <a 
                  href={evt.registration_url || '#'} 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="flex-1 flex items-center justify-center gap-1.5 text-xs font-semibold bg-purple-600 hover:bg-purple-700 text-white py-2 px-3 rounded-lg transition-colors cursor-pointer"
                >
                  Register Now <ExternalLink size={12} />
                </a>

                <button
                  onClick={() => handleAddToCalendar(evt)}
                  className="flex items-center gap-1 bg-slate-800/40 hover:bg-slate-800/80 border border-slate-700 hover:border-slate-600 text-slate-200 text-xs font-semibold py-2 px-3 rounded-lg transition-colors cursor-pointer"
                >
                  <CalendarPlus size={13} className="text-cyan-400" /> Add to Calendar
                </button>

                <button
                  onClick={() => onSaveEvent(evt)}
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
