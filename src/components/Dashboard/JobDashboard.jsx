import React, { useState } from 'react';
import { Briefcase, MapPin, DollarSign, ExternalLink, FileText, CheckCircle, Copy, Download, RefreshCw, X } from 'lucide-react';
import axios from 'axios';

export default function JobDashboard({ jobs, onSaveJob, savedJobIds = [] }) {
  const [selectedJob, setSelectedJob] = useState(null);
  const [docType, setDocType] = useState('cover_letter'); // 'cover_letter' or 'resume'
  const [userDetails, setUserDetails] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const [generatedDoc, setGeneratedDoc] = useState('');
  const [copySuccess, setCopySuccess] = useState(false);

  const handleGenerateDoc = async (job, type) => {
    setSelectedJob(job);
    setDocType(type);
    setGeneratedDoc('');
    setIsGenerating(true);

    try {
      const res = await axios.post('http://localhost:8000/api/action/generate-doc', {
        action_id: job.id,
        doc_type: type,
        user_details: userDetails || null
      });
      setGeneratedDoc(res.data.doc_content);
    } catch (err) {
      console.error(err);
      setGeneratedDoc('Failed to generate document. Please ensure the backend is running with Gemini API credentials.');
    } finally {
      setIsGenerating(false);
    }
  };

  const handleCopyToClipboard = () => {
    navigator.clipboard.writeText(generatedDoc);
    setCopySuccess(true);
    setTimeout(() => setCopySuccess(false), 2000);
  };

  const handleDownloadText = () => {
    const element = document.createElement("a");
    const file = new Blob([generatedDoc], { type: 'text/plain' });
    element.href = URL.createObjectURL(file);
    element.download = `${selectedJob.action_data.job_title.replace(/\s+/g, '_')}_${docType}.txt`;
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
  };

  if (!jobs || jobs.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center p-12 text-slate-400">
        <Briefcase size={40} className="text-slate-600 mb-3" />
        <p className="text-sm">No job listings found yet. Ask the agent to find jobs!</p>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-slide-in relative">
      <div className="flex items-center justify-between border-b border-slate-800 pb-3">
        <h2 className="text-xl font-bold font-heading text-white flex items-center gap-2">
          <Briefcase size={20} className="text-purple-400" />
          Discovered Job Opportunities
        </h2>
        <span className="text-xs text-slate-400">{jobs.length} Listings Available</span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {jobs.map((job) => {
          const isSaved = savedJobIds.includes(job.id);
          const data = job.action_data;
          
          return (
            <div 
              key={job.id} 
              className="p-5 rounded-2xl bg-slate-900/40 border border-slate-800 hover:border-purple-500/30 transition-all duration-300 flex flex-col justify-between glass-card relative"
            >
              <div>
                <div className="flex items-start justify-between mb-3">
                  <div>
                    <h3 className="text-base font-bold text-white leading-tight font-heading">{data.job_title}</h3>
                    <span className="text-sm font-semibold text-purple-400">{data.company}</span>
                  </div>
                  {isSaved && (
                    <span className="text-[10px] font-mono text-emerald-400 bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20 flex items-center gap-1">
                      <CheckCircle size={10} /> Saved
                    </span>
                  )}
                </div>

                {/* Badges/Details */}
                <div className="flex flex-wrap gap-y-2 gap-x-4 text-xs text-slate-300 mb-4">
                  <div className="flex items-center gap-1.5">
                    <MapPin size={13} className="text-cyan-400" />
                    <span>{data.location}</span>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <DollarSign size={13} className="text-emerald-400" />
                    <span>{data.salary}</span>
                  </div>
                </div>

                {/* Required Skills */}
                {data.skills && data.skills.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 mb-4">
                    {data.skills.map((skill, i) => (
                      <span 
                        key={i} 
                        className="text-[10px] font-mono font-medium bg-slate-800/80 text-slate-300 px-2 py-0.5 rounded border border-slate-700/60"
                      >
                        {skill}
                      </span>
                    ))}
                  </div>
                )}
              </div>

              {/* Action Buttons */}
              <div className="flex flex-wrap items-center gap-2 pt-3 border-t border-slate-800/60">
                <a 
                  href={data.job_url || '#'} 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="flex-1 flex items-center justify-center gap-1.5 text-xs font-semibold bg-purple-600 hover:bg-purple-700 text-white py-2 px-3 rounded-lg transition-colors cursor-pointer"
                >
                  Apply Now <ExternalLink size={12} />
                </a>
                
                <button
                  onClick={() => onSaveJob(job)}
                  className={`px-3 py-2 rounded-lg text-xs font-semibold border transition-all cursor-pointer ${
                    isSaved 
                      ? 'border-emerald-500/20 bg-emerald-500/10 text-emerald-400 hover:bg-emerald-500/20' 
                      : 'border-slate-700 hover:border-slate-600 bg-slate-800/40 text-slate-200 hover:bg-slate-800/80'
                  }`}
                >
                  {isSaved ? 'Saved' : 'Save Job'}
                </button>

                <button
                  onClick={() => handleGenerateDoc(job, 'cover_letter')}
                  className="p-2 bg-slate-800/40 hover:bg-purple-500/10 border border-slate-700 hover:border-purple-500/30 text-purple-400 rounded-lg transition-colors cursor-pointer"
                  title="Generate Cover Letter"
                >
                  <FileText size={14} />
                </button>
              </div>
            </div>
          );
        })}
      </div>

      {/* Document Generation Modal */}
      {selectedJob && (
        <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-2xl bg-slate-900 border border-slate-800 rounded-2xl flex flex-col shadow-2xl animate-scale-in max-h-[90vh]">
            {/* Header */}
            <div className="flex items-center justify-between p-4 border-b border-slate-800">
              <div>
                <h3 className="text-base font-bold text-white font-heading">
                  AI Career Document Writer
                </h3>
                <p className="text-xs text-slate-400">
                  Creating {docType.replace('_', ' ')} for {selectedJob.action_data.job_title} at {selectedJob.action_data.company}
                </p>
              </div>
              <button 
                onClick={() => setSelectedJob(null)}
                className="p-1 text-slate-400 hover:text-white rounded-md hover:bg-slate-800 cursor-pointer"
              >
                <X size={18} />
              </button>
            </div>

            {/* Document Options */}
            <div className="p-4 border-b border-slate-800/60 bg-slate-950/40 flex flex-col gap-3">
              <div className="flex gap-2">
                <button
                  onClick={() => handleGenerateDoc(selectedJob, 'cover_letter')}
                  className={`px-3 py-1.5 rounded-lg text-xs font-semibold cursor-pointer transition-all ${
                    docType === 'cover_letter' ? 'bg-purple-600 text-white' : 'bg-slate-800 text-slate-300 hover:bg-slate-700'
                  }`}
                >
                  Cover Letter
                </button>
                <button
                  onClick={() => handleGenerateDoc(selectedJob, 'resume')}
                  className={`px-3 py-1.5 rounded-lg text-xs font-semibold cursor-pointer transition-all ${
                    docType === 'resume' ? 'bg-purple-600 text-white' : 'bg-slate-800 text-slate-300 hover:bg-slate-700'
                  }`}
                >
                  Tailored Resume
                </button>
              </div>

              {/* User Background Input */}
              <div className="space-y-1">
                <label className="text-[11px] font-mono text-slate-400 uppercase">
                  Add details about your background (Optional):
                </label>
                <textarea
                  value={userDetails}
                  onChange={(e) => setUserDetails(e.target.value)}
                  placeholder="e.g. 4 years of Python & FastAPI engineering experience, led a team of 3 developers, built scalable systems."
                  className="w-full text-xs bg-slate-950 border border-slate-800 rounded-lg p-2 text-white focus:outline-none focus:border-purple-500 placeholder-slate-600 resize-none h-14"
                />
              </div>
            </div>

            {/* Body */}
            <div className="flex-1 overflow-y-auto p-4 bg-slate-950/20">
              {isGenerating ? (
                <div className="flex flex-col items-center justify-center py-12 text-slate-400 gap-2">
                  <RefreshCw size={24} className="animate-spin text-purple-400" />
                  <span className="text-xs">Synthesizing professional {docType.replace('_', ' ')}...</span>
                </div>
              ) : generatedDoc ? (
                <pre className="text-xs text-slate-200 whitespace-pre-wrap font-sans leading-relaxed border border-slate-800/80 bg-slate-950 p-4 rounded-xl max-h-[40vh] overflow-y-auto">
                  {generatedDoc}
                </pre>
              ) : (
                <div className="text-center py-6 text-slate-500 text-xs">
                  Click 'Cover Letter' or 'Tailored Resume' to start generating.
                </div>
              )}
            </div>

            {/* Footer */}
            {generatedDoc && !isGenerating && (
              <div className="p-4 border-b border-slate-800 flex justify-end gap-2 bg-slate-950/40">
                <button
                  onClick={handleCopyToClipboard}
                  className="flex items-center gap-1.5 text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 py-1.5 px-3 rounded-lg cursor-pointer"
                >
                  <Copy size={12} /> {copySuccess ? 'Copied!' : 'Copy'}
                </button>
                <button
                  onClick={handleDownloadText}
                  className="flex items-center gap-1.5 text-xs font-semibold bg-purple-600 hover:bg-purple-700 text-white py-1.5 px-3 rounded-lg cursor-pointer"
                >
                  <Download size={12} /> Download .txt
                </button>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
