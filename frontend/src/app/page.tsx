"use client";

import React, { useState, useEffect } from 'react';
import { 
  BarChart3, 
  Code2, 
  Terminal, 
  Sparkles, 
  RefreshCw, 
  AlertTriangle, 
  CheckCircle, 
  Flame, 
  Trash2, 
  Search, 
  Play, 
  ArrowRight,
  Database,
  History,
  Layers,
  Zap
} from 'lucide-react';
import Editor from '@monaco-editor/react';

// Theme colors
// Dark mode slate: background: #0b0f19, card: #161f30, primary: #6366f1, hover: #4f46e5

export default function Home() {
  const [activeTab, setActiveTab] = useState<'dashboard' | 'explorer' | 'suggestions' | 'agents'>('dashboard');
  
  // States for stats & insights
  const [stats, setStats] = useState<any>({
    screenViews: {},
    avgLatency: {},
    ctaStats: { views: 0, clicks: 0, ctr: 0 },
    errorCount: 0
  });
  const [insights, setInsights] = useState<any>({
    unused_screens: [],
    rage_clicks: [],
    latency_bottlenecks: []
  });
  const [loadingStats, setLoadingStats] = useState(true);

  // States for suggestions
  const [suggestions, setSuggestions] = useState<any[]>([]);
  const [selectedSuggestion, setSelectedSuggestion] = useState<any | null>(null);
  const [actionLogs, setActionLogs] = useState<string>("");
  const [actionLoading, setActionLoading] = useState(false);

  // States for explorer
  const [files, setFiles] = useState<any[]>([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [indexing, setIndexing] = useState(false);
  const [searching, setSearching] = useState(false);

  // States for agent console
  const [agentLogs, setAgentLogs] = useState<string[]>([]);
  const [runningAgent, setRunningAgent] = useState(false);

  // Chaos & Live Telemetry States
  const [injectingChaos, setInjectingChaos] = useState<string | null>(null);
  const [liveEvents, setLiveEvents] = useState<any[]>([]);

  const fetchLiveTelemetry = async () => {
    try {
      const res = await fetch('http://localhost:3001/api/v1/telemetry/?limit=8');
      const data = await res.json();
      setLiveEvents(data);
    } catch (err) {
      console.error("Error fetching live telemetry:", err);
    }
  };

  const triggerChaos = async (scenario: string) => {
    setInjectingChaos(scenario);
    try {
      const res = await fetch('http://localhost:3001/api/v1/telemetry/chaos', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ scenario })
      });
      await res.json();
      await fetchTelemetry();
      await fetchLiveTelemetry();
    } catch (err) {
      console.error("Error triggering chaos:", err);
    } finally {
      setInjectingChaos(null);
    }
  };

  const fetchTelemetry = async () => {
    setLoadingStats(true);
    try {
      const statsRes = await fetch('http://localhost:3001/api/v1/telemetry/stats');
      const statsData = await statsRes.json();
      setStats(statsData);

      const insightsRes = await fetch('http://localhost:3001/api/v1/telemetry/insights');
      const insightsData = await insightsRes.json();
      setInsights(insightsData);
    } catch (err) {
      console.error("Error fetching telemetry stats:", err);
    } finally {
      setLoadingStats(false);
    }
  };

  const fetchSuggestions = async () => {
    try {
      const res = await fetch('http://localhost:3001/api/v1/suggestions/');
      const data = await res.json();
      setSuggestions(data);
      if (data.length > 0 && !selectedSuggestion) {
        setSelectedSuggestion(data[0]);
      }
    } catch (err) {
      console.error("Error fetching suggestions:", err);
    }
  };

  const fetchFiles = async () => {
    try {
      const res = await fetch('http://localhost:3001/api/v1/explorer/files');
      const data = await res.json();
      setFiles(data);
    } catch (err) {
      console.error("Error listing files:", err);
    }
  };

  useEffect(() => {
    fetchTelemetry();
    fetchSuggestions();
    fetchFiles();
    fetchLiveTelemetry();
    
    const interval = setInterval(() => {
      fetchLiveTelemetry();
      // Also occasionally refresh stats silently
      fetch('http://localhost:3001/api/v1/telemetry/stats')
        .then(res => res.json())
        .then(data => setStats(data))
        .catch(e => {});
      fetch('http://localhost:3001/api/v1/telemetry/insights')
        .then(res => res.json())
        .then(data => setInsights(data))
        .catch(e => {});
    }, 3000);

    return () => clearInterval(interval);
  }, []);

  // Handle Evolution Trigger
  const runAgentPipeline = async () => {
    setRunningAgent(true);
    setAgentLogs(["Triggering LangGraph multi-agent orchestration...", "Connecting to specialist agents..."]);
    try {
      const res = await fetch('http://localhost:3001/api/v1/agent/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ project_id: 1 })
      });
      const data = await res.json();
      if (data.logs) {
        setAgentLogs(data.logs);
      }
      fetchSuggestions();
      fetchTelemetry();
    } catch (err: any) {
      setAgentLogs(prev => [...prev, `[ERROR] Pipeline failed: ${err.message}`]);
    } finally {
      setRunningAgent(false);
    }
  };

  // Suggestion Apply
  const applySuggestion = async (id: number) => {
    setActionLoading(true);
    setActionLogs("Deploying code refactor changes...\nStarting compiler verification sandbox...");
    try {
      const res = await fetch(`http://localhost:3001/api/v1/suggestions/${id}/apply`, {
        method: 'POST'
      });
      const data = await res.json();
      setActionLogs(data.logs || data.detail || "Success");
      fetchSuggestions();
      fetchTelemetry();
      fetchFiles();
      // Update selected
      const updated = suggestions.map(s => s.id === id ? { ...s, status: data.status } : s);
      setSuggestions(updated);
      setSelectedSuggestion(updated.find(s => s.id === id) || null);
    } catch (err: any) {
      setActionLogs(prev => prev + `\nDeploy failed: ${err.message}`);
    } finally {
      setActionLoading(false);
    }
  };

  // Suggestion Rollback
  const rollbackSuggestion = async (id: number) => {
    setActionLoading(true);
    setActionLogs("Initiating filesystem restore tags...");
    try {
      const res = await fetch(`http://localhost:3001/api/v1/suggestions/${id}/rollback`, {
        method: 'POST'
      });
      const data = await res.json();
      setActionLogs(data.message || data.detail || "Rolled back.");
      fetchSuggestions();
      fetchTelemetry();
      fetchFiles();
      // Update selected
      const updated = suggestions.map(s => s.id === id ? { ...s, status: "rolled_back" } : s);
      setSuggestions(updated);
      setSelectedSuggestion(updated.find(s => s.id === id) || null);
    } catch (err: any) {
      setActionLogs(prev => prev + `\nRollback failed: ${err.message}`);
    } finally {
      setActionLoading(false);
    }
  };

  // Re-index codebase
  const handleReindex = async () => {
    setIndexing(true);
    try {
      const res = await fetch('http://localhost:3001/api/v1/explorer/index', { method: 'POST' });
      const data = await res.json();
      alert(`Indexed ${data.snippets_indexed} chunks in ${data.files_scanned} files.`);
      fetchFiles();
    } catch (err) {
      console.error(err);
    } finally {
      setIndexing(false);
    }
  };

  // Semantic search query
  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!searchQuery) return;
    setSearching(true);
    try {
      const res = await fetch(`http://localhost:3001/api/v1/explorer/search?query=${encodeURIComponent(searchQuery)}`);
      const data = await res.json();
      setSearchResults(data);
    } catch (err) {
      console.error(err);
    } finally {
      setSearching(false);
    }
  };

  // Reset telemetry
  const handleResetTelemetry = async () => {
    if (confirm("Reset telemetry logs? This will wipe the aggregate behavior insights.")) {
      try {
        await fetch('http://localhost:3001/api/v1/telemetry/reset', { method: 'POST' });
        fetchTelemetry();
      } catch (err) {
        console.error(err);
      }
    }
  };

  return (
    <div className="flex h-screen bg-[#090d16] text-[#e2e8f0] overflow-hidden font-sans">
      {/* Sidebar Navigation */}
      <aside className="w-64 bg-[#111726] border-r border-[#1f293d] flex flex-col justify-between">
        <div>
          {/* Platform Header */}
          <div className="p-6 border-b border-[#1f293d] flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-tr from-indigo-500 to-purple-500 flex items-center justify-center shadow-lg shadow-indigo-500/30">
              <Sparkles className="w-4 h-4 text-white animate-pulse" />
            </div>
            <div>
              <h1 className="font-bold text-sm tracking-wide bg-gradient-to-r from-indigo-200 to-slate-200 bg-clip-text text-transparent">ANTIGRAVITY</h1>
              <p className="text-[10px] text-indigo-400 font-semibold tracking-wider uppercase">Living Software</p>
            </div>
          </div>

          {/* Nav links */}
          <nav className="p-4 space-y-1">
            <button 
              onClick={() => setActiveTab('dashboard')}
              className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm transition-all duration-300 ${activeTab === 'dashboard' ? 'bg-[#1b253b] text-indigo-400 font-medium border-l-4 border-indigo-500' : 'text-slate-400 hover:bg-[#151c2e] hover:text-slate-200'}`}
            >
              <BarChart3 className="w-4 h-4" />
              <span>Metrics & Insights</span>
            </button>

            <button 
              onClick={() => setActiveTab('explorer')}
              className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm transition-all duration-300 ${activeTab === 'explorer' ? 'bg-[#1b253b] text-indigo-400 font-medium border-l-4 border-indigo-500' : 'text-slate-400 hover:bg-[#151c2e] hover:text-slate-200'}`}
            >
              <Code2 className="w-4 h-4" />
              <span>Codebase Explorer</span>
            </button>

            <button 
              onClick={() => setActiveTab('suggestions')}
              className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm transition-all duration-300 ${activeTab === 'suggestions' ? 'bg-[#1b253b] text-indigo-400 font-medium border-l-4 border-indigo-500' : 'text-slate-400 hover:bg-[#151c2e] hover:text-slate-200'}`}
            >
              <Layers className="w-4 h-4" />
              <span>AISuggestions Ledger</span>
              {suggestions.filter(s => s.status === 'pending').length > 0 && (
                <span className="ml-auto w-5 h-5 rounded-full bg-indigo-500 text-white text-[10px] flex items-center justify-center font-bold">
                  {suggestions.filter(s => s.status === 'pending').length}
                </span>
              )}
            </button>

            <button 
              onClick={() => setActiveTab('agents')}
              className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm transition-all duration-300 ${activeTab === 'agents' ? 'bg-[#1b253b] text-indigo-400 font-medium border-l-4 border-indigo-500' : 'text-slate-400 hover:bg-[#151c2e] hover:text-slate-200'}`}
            >
              <Terminal className="w-4 h-4" />
              <span>Agent Console</span>
            </button>
          </nav>
        </div>

        {/* Footer actions */}
        <div className="p-4 border-t border-[#1f293d] space-y-2 text-xs">
          <div className="flex justify-between items-center text-slate-500">
            <span>Engine API Status</span>
            <span className="flex items-center gap-1.5 text-emerald-400 font-semibold">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-ping" />
              Online
            </span>
          </div>
          <button 
            onClick={fetchTelemetry}
            className="w-full flex items-center justify-center gap-2 py-2.5 px-3 rounded-lg border border-[#1f293d] hover:bg-[#161e30] text-slate-400 hover:text-slate-200 transition duration-200 cursor-pointer"
          >
            <RefreshCw className="w-3 h-3" />
            <span>Sync Live Telemetry</span>
          </button>
        </div>
      </aside>

      {/* Main Content Pane */}
      <main className="flex-1 flex flex-col overflow-hidden bg-[#0a0f1d]">
        {/* Header */}
        <header className="h-16 border-b border-[#1f293d] px-8 flex justify-between items-center bg-[#111726]">
          <h2 className="text-lg font-semibold tracking-wide text-slate-100 uppercase">
            {activeTab === 'dashboard' && "Telemetry & Behavioral Intelligence"}
            {activeTab === 'explorer' && "Semantic Codebase Explorer"}
            {activeTab === 'suggestions' && "AI-Driven Suggestion Ledger"}
            {activeTab === 'agents' && "LangGraph Cooperative Specialist Console"}
          </h2>
          {activeTab === 'dashboard' && (
            <button 
              onClick={handleResetTelemetry}
              className="text-xs text-rose-400 hover:text-rose-300 border border-rose-950/50 bg-rose-950/20 px-3 py-1.5 rounded-lg transition cursor-pointer"
            >
              Reset Logs
            </button>
          )}
        </header>

        {/* Scrollable Container */}
        <div className="flex-1 overflow-y-auto p-8 space-y-6">
          
          {/* TAB 1: DASHBOARD */}
          {activeTab === 'dashboard' && (() => {
            const calculateHealth = () => {
              let score = 100;
              if (insights.latency_bottlenecks?.length > 0) {
                score -= insights.latency_bottlenecks.length * 20;
              }
              if (insights.rage_clicks?.length > 0) {
                const count = insights.rage_clicks.reduce((acc: number, item: any) => acc + (item.clicks_count || 1), 0);
                score -= count * 5;
              }
              if (stats.ctaStats?.views > 0 && stats.ctaStats?.ctr < 5.0) {
                score -= 15;
              }
              if (stats.errorCount > 0) {
                score -= stats.errorCount * 15;
              }
              return Math.max(10, score);
            };

            const systemHealth = calculateHealth();

            return (
              <div className="space-y-6">
                
                {/* Gauge & Chaos panel */}
                <div className="grid grid-cols-3 gap-6">
                  
                  {/* Circular Health Gauge */}
                  <div className="bg-[#111726] border border-[#1f293d] p-6 rounded-2xl flex flex-col items-center justify-center relative overflow-hidden group hover:border-[#2f3d59] transition duration-300">
                    <h3 className="text-xs text-slate-400 font-semibold uppercase tracking-wider mb-4">System Health Index</h3>
                    <div className="relative w-36 h-36 flex items-center justify-center">
                      <svg className="w-full h-full transform -rotate-90" viewBox="0 0 100 100">
                        <circle
                          cx="50"
                          cy="50"
                          r="40"
                          className="stroke-[#1f293d] fill-transparent"
                          strokeWidth="8"
                        />
                        <circle
                          cx="50"
                          cy="50"
                          r="40"
                          className="fill-transparent transition-all duration-1000 ease-out"
                          stroke={systemHealth >= 80 ? "#10b981" : systemHealth >= 50 ? "#f59e0b" : "#ef4444"}
                          strokeWidth="8"
                          strokeDasharray="251.2"
                          strokeDashoffset={251.2 - (251.2 * systemHealth) / 100}
                          strokeLinecap="round"
                        />
                      </svg>
                      <div className="absolute text-center">
                        <span className="text-4xl font-extrabold text-white tracking-tight">{systemHealth}%</span>
                        <span className={`block text-[10px] font-bold uppercase mt-1 ${systemHealth >= 80 ? 'text-emerald-400' : systemHealth >= 50 ? 'text-amber-400' : 'text-rose-400'}`}>
                          {systemHealth >= 80 ? 'Healthy' : systemHealth >= 50 ? 'Warning' : 'Critical'}
                        </span>
                      </div>
                    </div>
                    <p className="text-[10px] text-slate-500 mt-4 text-center">
                      Real-time health coefficient indexed from live DuckDB anomalies
                    </p>
                  </div>

                  {/* Chaos Panel */}
                  <div className="col-span-2 bg-[#111726] border border-[#1f293d] p-6 rounded-2xl flex flex-col justify-between hover:border-[#2f3d59] transition duration-300">
                    <div>
                      <div className="flex justify-between items-start">
                        <div>
                          <h3 className="font-bold text-slate-100 text-sm">Chaos Engineering Simulator</h3>
                          <p className="text-xs text-slate-400 mt-1">
                            Inject synthetic behavior anomalies to validate self-healing multi-agent pipelines in real-time.
                          </p>
                        </div>
                        <Flame className="w-5 h-5 text-[#6366f1] animate-pulse" />
                      </div>
                      
                      <div className="grid grid-cols-2 gap-3 mt-4">
                        <button
                          onClick={() => triggerChaos("latency")}
                          disabled={!!injectingChaos}
                          className="text-xs bg-[#161f30] hover:bg-[#1d2942] border border-[#1f293d] text-slate-300 font-semibold px-4 py-2.5 rounded-xl flex items-center justify-between transition cursor-pointer"
                        >
                          <span>🐢 Simulate Latency Spike (1.2s)</span>
                          <span className="text-[9px] px-1.5 py-0.5 rounded bg-rose-500/10 text-rose-400">Reports</span>
                        </button>
                        <button
                          onClick={() => triggerChaos("rage_click")}
                          disabled={!!injectingChaos}
                          className="text-xs bg-[#161f30] hover:bg-[#1d2942] border border-[#1f293d] text-slate-300 font-semibold px-4 py-2.5 rounded-xl flex items-center justify-between transition cursor-pointer"
                        >
                          <span>🔥 Simulate Rage Clicking</span>
                          <span className="text-[9px] px-1.5 py-0.5 rounded bg-orange-500/10 text-orange-400">Sidebar</span>
                        </button>
                        <button
                          onClick={() => triggerChaos("cta_low")}
                          disabled={!!injectingChaos}
                          className="text-xs bg-[#161f30] hover:bg-[#1d2942] border border-[#1f293d] text-slate-300 font-semibold px-4 py-2.5 rounded-xl flex items-center justify-between transition cursor-pointer"
                        >
                          <span>📉 Simulate Low CTR (2.0%)</span>
                          <span className="text-[9px] px-1.5 py-0.5 rounded bg-purple-500/10 text-purple-400">Subscribe</span>
                        </button>
                        <button
                          onClick={() => triggerChaos("error")}
                          disabled={!!injectingChaos}
                          className="text-xs bg-[#161f30] hover:bg-[#1d2942] border border-[#1f293d] text-slate-300 font-semibold px-4 py-2.5 rounded-xl flex items-center justify-between transition cursor-pointer"
                        >
                          <span>⚠️ Simulate Browser Crash</span>
                          <span className="text-[9px] px-1.5 py-0.5 rounded bg-rose-500/10 text-rose-400">Global</span>
                        </button>
                      </div>
                    </div>
                    
                    <div className="flex gap-4 mt-4 pt-4 border-t border-[#1f293d]/50 items-center justify-between">
                      <span className="text-xs text-slate-400 font-medium">
                        {injectingChaos ? `Injected scenario: ${injectingChaos}...` : "Simulator standby. Ready to trigger."}
                      </span>
                      <div className="flex gap-2">
                        <button
                          onClick={() => triggerChaos("all")}
                          disabled={!!injectingChaos}
                          className="text-xs bg-indigo-500 hover:bg-indigo-600 text-white font-bold px-4 py-2 rounded-xl transition cursor-pointer flex items-center gap-1.5"
                        >
                          <Zap className="w-3.5 h-3.5" />
                          Inject All
                        </button>
                        <button
                          onClick={handleResetTelemetry}
                          className="text-xs border border-rose-950/50 bg-rose-950/20 text-rose-400 hover:text-rose-300 px-4 py-2 rounded-xl transition cursor-pointer"
                        >
                          Purge Log
                        </button>
                      </div>
                    </div>
                  </div>

                </div>

                {/* Telemetry Numbers grid */}
                <div className="grid grid-cols-4 gap-6">
                  
                  {/* Total Views Card */}
                  <div className="bg-[#111726] border border-[#1f293d] p-6 rounded-2xl relative overflow-hidden group hover:border-[#2f3d59] transition duration-300">
                    <div className="flex justify-between items-start">
                      <div>
                        <p className="text-xs text-slate-500 font-semibold uppercase tracking-wider">Total Actions</p>
                        <h3 className="text-3xl font-bold mt-2 text-slate-100">
                          {(Object.values(stats.screenViews || {}) as number[]).reduce((a: number, b: number) => a + b, 0)}
                        </h3>
                      </div>
                      <div className="w-10 h-10 rounded-xl bg-indigo-500/10 flex items-center justify-center text-indigo-400">
                        <BarChart3 className="w-5 h-5" />
                      </div>
                    </div>
                    <div className="mt-4 text-[11px] text-slate-400 flex items-center gap-1.5">
                      <span className="text-emerald-400 font-medium">Synced</span> logs from SQLite database
                    </div>
                  </div>

                  {/* Conversion CTR Card */}
                  <div className="bg-[#111726] border border-[#1f293d] p-6 rounded-2xl relative overflow-hidden group hover:border-[#2f3d59] transition duration-300">
                    <div className="flex justify-between items-start">
                      <div>
                        <p className="text-xs text-slate-500 font-semibold uppercase tracking-wider">CTR Conversion</p>
                        <h3 className="text-3xl font-bold mt-2 text-slate-100">
                          {stats.ctaStats?.ctr}%
                        </h3>
                      </div>
                      <div className="w-10 h-10 rounded-xl bg-purple-500/10 flex items-center justify-center text-purple-400">
                        <Zap className="w-5 h-5" />
                      </div>
                    </div>
                    <div className="mt-4 text-[11px] text-slate-400 flex items-center gap-1.5">
                      <span>Views: {stats.ctaStats?.views} | Clicks: {stats.ctaStats?.clicks}</span>
                    </div>
                  </div>

                  {/* Error count Card */}
                  <div className="bg-[#111726] border border-[#1f293d] p-6 rounded-2xl relative overflow-hidden group hover:border-[#2f3d59] transition duration-300">
                    <div className="flex justify-between items-start">
                      <div>
                        <p className="text-xs text-slate-500 font-semibold uppercase tracking-wider">JS Exceptions</p>
                        <h3 className={`text-3xl font-bold mt-2 ${stats.errorCount > 0 ? 'text-rose-400' : 'text-slate-100'}`}>
                          {stats.errorCount}
                        </h3>
                      </div>
                      <div className={`w-10 h-10 rounded-xl ${stats.errorCount > 0 ? 'bg-rose-500/10 text-rose-400' : 'bg-slate-500/10 text-slate-400'} flex items-center justify-center`}>
                        <AlertTriangle className="w-5 h-5" />
                      </div>
                    </div>
                    <div className="mt-4 text-[11px] text-slate-400">
                      {stats.errorCount > 0 ? "Attention required!" : "Healthy environment state"}
                    </div>
                  </div>

                  {/* Rage clicks Card */}
                  <div className="bg-[#111726] border border-[#1f293d] p-6 rounded-2xl relative overflow-hidden group hover:border-[#2f3d59] transition duration-300">
                    <div className="flex justify-between items-start">
                      <div>
                        <p className="text-xs text-slate-500 font-semibold uppercase tracking-wider">Rage Clicks</p>
                        <h3 className="text-3xl font-bold mt-2 text-slate-100">
                          {insights.rage_clicks?.length || 0}
                        </h3>
                      </div>
                      <div className="w-10 h-10 rounded-xl bg-orange-500/10 flex items-center justify-center text-orange-400">
                        <Flame className="w-5 h-5" />
                      </div>
                    </div>
                    <div className="mt-4 text-[11px] text-slate-400">
                      Frustrated user intervals recorded
                    </div>
                  </div>

                </div>

                {/* Anomaly Alerts / Recommendations */}
                <div className="grid grid-cols-3 gap-6">
                  
                  {/* Latency bottleneck alerts */}
                  <div className="col-span-2 bg-[#111726] border border-[#1f293d] rounded-2xl p-6">
                    <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-400 mb-4 flex items-center gap-2">
                      <AlertTriangle className="w-4 h-4 text-amber-500" />
                      Detected Latency & Render Bottlenecks
                    </h3>
                    
                    {insights.latency_bottlenecks?.length === 0 ? (
                      <div className="py-8 text-center text-slate-500 text-sm">No critical performance slowdowns detected.</div>
                    ) : (
                      <div className="space-y-4">
                        {insights.latency_bottlenecks.map((item: any, i: number) => (
                          <div key={i} className="flex justify-between items-start bg-[#161f30] border border-[#1f293d] p-4 rounded-xl">
                            <div>
                              <div className="flex items-center gap-2">
                                <span className="font-semibold text-sm text-slate-200">{item.screen} Screen</span>
                                <span className="text-xs font-bold px-2 py-0.5 rounded-full bg-rose-500/10 text-rose-400">{item.avg_latency_ms}ms avg</span>
                              </div>
                              <p className="text-xs text-slate-400 mt-2">{item.recommendation}</p>
                            </div>
                            <button 
                              onClick={() => setActiveTab('agents')}
                              className="text-xs font-semibold bg-indigo-500 hover:bg-indigo-600 text-white px-3 py-1.5 rounded-lg flex items-center gap-1.5 cursor-pointer"
                            >
                              <span>Evolve Screen</span>
                              <ArrowRight className="w-3.5 h-3.5" />
                            </button>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* Navigation pruning alerts */}
                  <div className="bg-[#111726] border border-[#1f293d] rounded-2xl p-6">
                    <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-400 mb-4 flex items-center gap-2">
                      <Trash2 className="w-4 h-4 text-rose-500" />
                      Unused Screen Candidates
                    </h3>

                    {insights.unused_screens?.length === 0 ? (
                      <div className="py-8 text-center text-slate-500 text-sm">All screens meet engagement thresholds.</div>
                    ) : (
                      <div className="space-y-4">
                        {insights.unused_screens.map((item: any, i: number) => (
                          <div key={i} className="bg-[#161f30] border border-[#1f293d] p-4 rounded-xl space-y-2">
                            <div className="flex justify-between items-center">
                              <span className="font-semibold text-sm text-slate-200">{item.screen}</span>
                              <span className="text-[10px] bg-amber-500/10 text-amber-400 font-bold px-2 py-0.5 rounded">
                                {item.percentage}% traffic
                              </span>
                            </div>
                            <p className="text-xs text-slate-400 leading-relaxed">{item.reason}</p>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>

                </div>

                {/* Bottom Row - Screen Engagement & Live Telemetry log stream */}
                <div className="grid grid-cols-2 gap-6">
                  
                  {/* Screen Engagement */}
                  <div className="bg-[#111726] border border-[#1f293d] rounded-2xl p-6">
                    <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-400 mb-6">Screen Engagement Analytics</h3>
                    {Object.keys(stats.screenViews || {}).length === 0 ? (
                      <div className="py-8 text-center text-slate-500 text-sm">No page views recorded yet.</div>
                    ) : (
                      <div className="space-y-4">
                        {Object.entries(stats.screenViews).map(([screen, count]: any) => {
                          const total = Object.values(stats.screenViews).reduce((a: any, b: any) => a + b, 0) as number;
                          const percentage = Math.round((count / total) * 100);
                          return (
                            <div key={screen} className="space-y-2">
                              <div className="flex justify-between text-xs font-semibold text-slate-300">
                                <span>{screen}</span>
                                <span>{count} views ({percentage}%)</span>
                              </div>
                              <div className="h-2.5 w-full bg-[#1e293b] rounded-full overflow-hidden">
                                <div 
                                  className={`h-full bg-gradient-to-r ${screen === 'LegacyPortal' ? 'from-rose-500 to-orange-400' : 'from-indigo-500 to-purple-500'} rounded-full`}
                                  style={{ width: `${percentage}%` }}
                                />
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    )}
                  </div>

                  {/* Live Telemetry Stream */}
                  <div className="bg-[#111726] border border-[#1f293d] rounded-2xl p-6 flex flex-col h-[340px]">
                    <div className="flex justify-between items-center mb-4">
                      <h3 className="text-sm font-semibold uppercase tracking-wider text-slate-400 flex items-center gap-2">
                        <div className="w-2 h-2 rounded-full bg-emerald-500 animate-ping" />
                        Live Telemetry Log Feed
                      </h3>
                      <span className="text-[10px] text-indigo-400 font-bold uppercase font-mono bg-indigo-500/10 px-2 py-0.5 rounded">
                        Listening
                      </span>
                    </div>
                    
                    <div className="flex-1 overflow-y-auto space-y-2 pr-2 max-h-[240px] font-mono text-[11px]">
                      {liveEvents.length === 0 ? (
                        <div className="py-12 text-center text-slate-500">Waiting for telemetry events...</div>
                      ) : (
                        liveEvents.map((evt: any) => {
                          let badgeColor = "bg-indigo-500/10 text-indigo-400";
                          let detailStr = "";
                          
                          if (evt.type === "performance") {
                            badgeColor = "bg-rose-500/10 text-rose-400";
                            detailStr = `latency: ${evt.details.latency}ms`;
                          } else if (evt.type === "error") {
                            badgeColor = "bg-rose-600/20 text-rose-400 font-bold border border-rose-500/10";
                            detailStr = evt.details.message || "Uncaught Exception";
                          } else if (evt.type === "click" && evt.details.rage === "true") {
                            badgeColor = "bg-orange-500/15 text-orange-400 font-bold";
                            detailStr = "RAGE CLICK";
                          } else if (evt.type.startsWith("cta_")) {
                            badgeColor = "bg-purple-500/10 text-purple-400";
                            detailStr = `conversion event`;
                          } else {
                            detailStr = `action recorded`;
                          }

                          return (
                            <div key={evt.id} className="flex justify-between items-center bg-[#151c2d] border border-[#1f293d]/50 p-2.5 rounded-lg hover:border-slate-700 transition">
                              <div className="flex items-center gap-2.5 truncate">
                                <span className={`px-2 py-0.5 rounded text-[10px] uppercase font-bold tracking-wide ${badgeColor}`}>
                                  {evt.type}
                                </span>
                                <span className="text-slate-300 truncate font-semibold">{evt.screen}</span>
                              </div>
                              <span className="text-slate-500 text-[10px] ml-4 truncate">{detailStr}</span>
                            </div>
                          );
                        })
                      )}
                    </div>
                  </div>

                </div>

              </div>
            );
          })()}

          {/* TAB 2: EXPLORER */}
          {activeTab === 'explorer' && (
            <div className="space-y-6">
              
              <div className="bg-[#111726] border border-[#1f293d] rounded-2xl p-6 space-y-6">
                
                {/* Search Bar / Reindex */}
                <div className="flex gap-4">
                  <form onSubmit={handleSearch} className="flex-1 relative">
                    <input 
                      type="text"
                      placeholder="Semantically search components (e.g. 'reports caching' or 'subscribe conversion button')..."
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      className="w-full bg-[#0a0f1d] border border-[#1f293d] rounded-xl py-3 pl-11 pr-4 text-sm focus:outline-none focus:border-indigo-500 text-slate-100 placeholder-slate-500 transition duration-200"
                    />
                    <Search className="w-5 h-5 text-slate-500 absolute left-4 top-3" />
                  </form>
                  <button 
                    onClick={handleReindex}
                    disabled={indexing}
                    className="bg-indigo-500 hover:bg-indigo-600 disabled:bg-indigo-500/40 text-white text-sm font-semibold px-5 py-3 rounded-xl flex items-center gap-2 cursor-pointer transition"
                  >
                    <RefreshCw className={`w-4 h-4 ${indexing ? 'animate-spin' : ''}`} />
                    <span>{indexing ? 'Indexing...' : 'Index Repository'}</span>
                  </button>
                </div>

                {/* Code files catalog */}
                {!searchResults.length && (
                  <div>
                    <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500 mb-3 flex items-center gap-2">
                      <Database className="w-4 h-4" />
                      Client Application Files ({files.length})
                    </h3>
                    <div className="grid grid-cols-3 gap-4">
                      {files.map((file, idx) => (
                        <div key={idx} className="bg-[#161f30] border border-[#1f293d] p-4 rounded-xl flex items-center gap-3">
                          <div className="w-10 h-10 bg-indigo-500/10 rounded-lg flex items-center justify-center text-indigo-400">
                            <Code2 className="w-5 h-5" />
                          </div>
                          <div>
                            <div className="font-semibold text-xs text-slate-200">{file.filename}</div>
                            <div className="text-[10px] text-slate-500 mt-1">{(file.size_bytes / 1024).toFixed(2)} KB</div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Search Results Display */}
                {searchResults.length > 0 && (
                  <div className="space-y-4">
                    <div className="flex justify-between items-center">
                      <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                        Semantic Match Results ({searchResults.length})
                      </h3>
                      <button 
                        onClick={() => setSearchResults([])}
                        className="text-xs text-indigo-400 hover:text-indigo-300 font-semibold"
                      >
                        Reset Search
                      </button>
                    </div>
                    
                    <div className="space-y-4">
                      {searchResults.map((res: any, idx: number) => (
                        <div key={idx} className="bg-[#0a0f1d] border border-[#1f293d] rounded-xl overflow-hidden">
                          <div className="bg-[#161f30] border-b border-[#1f293d] px-4 py-3 flex justify-between items-center">
                            <div className="flex items-center gap-2">
                              <span className="text-xs font-bold px-2 py-0.5 rounded bg-indigo-500/10 text-indigo-400 capitalize">{res.type}</span>
                              <span className="font-semibold text-xs text-slate-300">{res.filename} &gt; {res.name}</span>
                            </div>
                            <span className="text-[10px] text-slate-500">Score: {res.score.toFixed(3)}</span>
                          </div>
                          <div className="p-4 overflow-x-auto text-[11px] font-mono bg-[#070b14] text-slate-300 whitespace-pre">
                            {res.code}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

              </div>

            </div>
          )}

          {/* TAB 3: AISUGGESTIONS LEDGER */}
          {activeTab === 'suggestions' && (
            <div className="grid grid-cols-3 gap-6 items-start">
              
              {/* Suggestion List (Left 1 col) */}
              <div className="bg-[#111726] border border-[#1f293d] rounded-2xl overflow-hidden">
                <div className="p-4 border-b border-[#1f293d] bg-[#161f30]">
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">Suggestions Catalog</h3>
                </div>
                
                {suggestions.length === 0 ? (
                  <div className="p-8 text-center text-slate-500 text-xs">
                    No evolution refactoring suggestions generated yet.<br/>
                    Go to the <strong>Agent Console</strong> to run the analyzer graph!
                  </div>
                ) : (
                  <div className="divide-y divide-[#1f293d]">
                    {suggestions.map((sugg) => (
                      <button
                        key={sugg.id}
                        onClick={() => setSelectedSuggestion(sugg)}
                        className={`w-full text-left p-4 hover:bg-[#151c2d] transition duration-200 block ${selectedSuggestion?.id === sugg.id ? 'bg-[#1b253b] border-l-4 border-indigo-500' : ''}`}
                      >
                        <div className="flex justify-between items-start gap-2">
                          <span className="font-bold text-xs text-slate-200 line-clamp-1">{sugg.title}</span>
                          <span className={`text-[9px] font-bold uppercase px-1.5 py-0.5 rounded whitespace-nowrap ${sugg.status === 'deployed' ? 'bg-emerald-500/10 text-emerald-400' : sugg.status === 'sandbox_failed' ? 'bg-rose-500/10 text-rose-400' : 'bg-amber-500/10 text-amber-400'}`}>
                            {sugg.status.replace('_', ' ')}
                          </span>
                        </div>
                        <p className="text-[11px] text-slate-400 mt-1.5 line-clamp-2 leading-relaxed">{sugg.description}</p>
                        <div className="flex gap-2 mt-3 text-[10px] text-slate-500">
                          <span className="px-1.5 py-0.5 bg-[#0a0f1d] rounded">Risk: {sugg.risk}</span>
                          <span className="px-1.5 py-0.5 bg-[#0a0f1d] rounded">Conf: {sugg.confidence}%</span>
                        </div>
                      </button>
                    ))}
                  </div>
                )}
              </div>

              {/* Suggestion Details Pane (Right 2 cols) */}
              <div className="col-span-2 space-y-6">
                
                {selectedSuggestion ? (
                  <div className="bg-[#111726] border border-[#1f293d] rounded-2xl p-6 space-y-6">
                    
                    {/* Header of Suggestion */}
                    <div className="flex justify-between items-start border-b border-[#1f293d] pb-4">
                      <div>
                        <h3 className="text-base font-bold text-slate-100">{selectedSuggestion.title}</h3>
                        <p className="text-xs text-slate-400 mt-1">{selectedSuggestion.description}</p>
                      </div>
                      <div className="flex gap-2">
                        {selectedSuggestion.status === 'deployed' ? (
                          <button 
                            onClick={() => rollbackSuggestion(selectedSuggestion.id)}
                            disabled={actionLoading}
                            className="bg-rose-600 hover:bg-rose-700 disabled:bg-rose-600/40 text-white font-semibold text-xs px-4 py-2 rounded-lg cursor-pointer flex items-center gap-1.5 shadow"
                          >
                            <History className="w-3.5 h-3.5" />
                            <span>Roll Back Changes</span>
                          </button>
                        ) : (
                          <button 
                            onClick={() => applySuggestion(selectedSuggestion.id)}
                            disabled={actionLoading}
                            className="bg-emerald-600 hover:bg-emerald-700 disabled:bg-emerald-600/40 text-white font-semibold text-xs px-4 py-2 rounded-lg cursor-pointer flex items-center gap-1.5 shadow shadow-emerald-600/20"
                          >
                            <Play className="w-3.5 h-3.5" />
                            <span>Run Sandbox & Deploy</span>
                          </button>
                        )}
                      </div>
                    </div>

                    {/* Explanations block */}
                    <div className="grid grid-cols-2 gap-4 text-xs">
                      <div className="bg-[#161f30] border border-[#1f293d] p-4 rounded-xl">
                        <div className="font-semibold text-slate-400">Behavioral Diagnostic</div>
                        <p className="text-slate-300 mt-2 leading-relaxed">{selectedSuggestion.explanation?.why}</p>
                      </div>
                      <div className="bg-[#161f30] border border-[#1f293d] p-4 rounded-xl">
                        <div className="font-semibold text-slate-400">Estimated Business Impact</div>
                        <p className="text-slate-300 mt-2 leading-relaxed">{selectedSuggestion.explanation?.expected_impact}</p>
                        {selectedSuggestion.explanation?.performance_impact && (
                          <div className="text-indigo-400 font-semibold mt-2">
                            🚀 {selectedSuggestion.explanation.performance_impact}
                          </div>
                        )}
                      </div>
                    </div>

                    {/* Monaco Editor Diff Viewer */}
                    <div className="space-y-2">
                      <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400">Code Patch View</h4>
                      
                      {selectedSuggestion.diff_content?.map((patch: any, idx: number) => (
                        <div key={idx} className="border border-[#1f293d] rounded-xl overflow-hidden bg-[#070b14]">
                          <div className="bg-[#161f30] px-4 py-2 text-xs font-semibold text-slate-300 border-b border-[#1f293d]">
                            File: {patch.filename}
                          </div>
                          <div className="grid grid-cols-2 divide-x divide-[#1f293d]">
                            {/* Before */}
                            <div className="p-4">
                              <span className="text-[10px] font-bold text-rose-400 uppercase tracking-wider block mb-2">- Original Code</span>
                              <div className="text-[11px] font-mono whitespace-pre overflow-x-auto text-slate-400">
                                {patch.before}
                              </div>
                            </div>
                            {/* After */}
                            <div className="p-4 bg-indigo-950/5">
                              <span className="text-[10px] font-bold text-emerald-400 uppercase tracking-wider block mb-2">+ Refactored Code</span>
                              <div className="text-[11px] font-mono whitespace-pre overflow-x-auto text-slate-200">
                                {patch.after}
                              </div>
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>

                    {/* Sandbox Outputs console */}
                    {actionLogs && (
                      <div className="bg-[#05070f] border border-[#1f293d] rounded-xl p-4 space-y-2">
                        <div className="flex justify-between items-center text-xs font-semibold text-slate-400 border-b border-[#1f293d]/50 pb-1.5">
                          <span>Sandbox Runner Logs</span>
                          <span className="text-[10px] text-indigo-400 font-bold uppercase">Ready</span>
                        </div>
                        <div className="font-mono text-[10px] text-slate-400 whitespace-pre overflow-x-auto max-h-32">
                          {actionLogs}
                        </div>
                      </div>
                    )}

                  </div>
                ) : (
                  <div className="bg-[#111726] border border-[#1f293d] rounded-2xl p-12 text-center text-slate-500">
                    Select a suggestion on the left to inspect logs and deploy optimizations.
                  </div>
                )}

              </div>

            </div>
          )}

          {/* TAB 4: AGENT CONSOLE */}
          {activeTab === 'agents' && (() => {
            const getActiveAgentNode = () => {
              if (!runningAgent) return null;
              if (agentLogs.length === 0) return "telemetry";
              const lastLog = agentLogs[agentLogs.length - 1] || "";
              if (lastLog.includes("Telemetry") || lastLog.includes("DuckDB")) {
                return "telemetry";
              }
              if (lastLog.includes("Repository") || lastLog.includes("Located target files") || lastLog.includes("locate_files")) {
                return "repository";
              }
              if (lastLog.includes("Coordinator") || lastLog.includes("suggestions") || lastLog.includes("completion")) {
                return "coordinator";
              }
              for (let i = agentLogs.length - 1; i >= 0; i--) {
                const l = agentLogs[i];
                if (l.includes("Coordinator") || l.includes("suggestions")) return "coordinator";
                if (l.includes("Repository") || l.includes("Located target files")) return "repository";
                if (l.includes("Telemetry")) return "telemetry";
              }
              return "telemetry";
            };

            const activeAgentNode = getActiveAgentNode();

            return (
              <div className="space-y-6">
                
                {/* CSS slide keyframes inserted inside page */}
                <style dangerouslySetInnerHTML={{__html: `
                  @keyframes slide-path {
                    0% { left: -30%; }
                    100% { left: 110%; }
                  }
                  .animate-slide-path {
                    position: absolute;
                    height: 100%;
                    width: 30%;
                    background: linear-gradient(90deg, transparent, rgba(99, 102, 241, 0.7), transparent);
                    animation: slide-path 1.5s infinite linear;
                  }
                `}} />

                <div className="bg-[#111726] border border-[#1f293d] rounded-2xl p-6 space-y-6">
                  
                  {/* Trigger Button */}
                  <div className="flex justify-between items-center pb-4 border-b border-[#1f293d]/50">
                    <div>
                      <h3 className="font-bold text-slate-100 text-sm">Trigger Autonomous Agent Pipeline</h3>
                      <p className="text-xs text-slate-400 mt-1">
                        Runs the LangGraph agent routing specialists to examine DuckDB telemetry logs, search code, and draft new proposals.
                      </p>
                    </div>
                    
                    <button 
                      onClick={runAgentPipeline}
                      disabled={runningAgent}
                      className="bg-gradient-to-r from-indigo-500 to-purple-600 hover:from-indigo-600 hover:to-purple-700 disabled:opacity-50 text-white text-sm font-bold px-6 py-3.5 rounded-xl shadow-lg shadow-indigo-600/20 flex items-center gap-2 cursor-pointer transition duration-300"
                    >
                      <Play className={`w-4 h-4 ${runningAgent ? 'animate-spin' : ''}`} />
                      <span>{runningAgent ? 'Running agents graph...' : 'Trigger Evolution Cycle'}</span>
                    </button>
                  </div>

                  {/* LangGraph Multi-Agent Visual Flowchart */}
                  <div className="bg-[#0b0e17] border border-[#1f293d]/70 rounded-2xl p-8">
                    <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-6 flex items-center gap-2">
                      <Layers className="w-4 h-4 text-indigo-400" />
                      LangGraph Cooperative Agent State Graph
                    </h4>
                    
                    <div className="grid grid-cols-5 items-center gap-2 relative">
                      
                      {/* Node 1: Telemetry Specialist */}
                      <div className={`col-span-1 border p-5 rounded-2xl text-center transition-all duration-500 relative bg-[#111726] ${
                        activeAgentNode === "telemetry" 
                          ? "border-indigo-500 shadow-[0_0_15px_rgba(99,102,241,0.25)] ring-1 ring-indigo-500" 
                          : "border-[#1f293d]"
                      }`}>
                        <div className={`w-10 h-10 rounded-xl mx-auto flex items-center justify-center mb-3 transition-colors duration-300 ${
                          activeAgentNode === "telemetry" ? "bg-indigo-500 text-white animate-pulse" : "bg-indigo-500/10 text-indigo-400"
                        }`}>
                          <BarChart3 className="w-5 h-5" />
                        </div>
                        <h5 className="font-bold text-xs text-slate-200">Telemetry Specialist</h5>
                        <p className="text-[10px] text-slate-500 mt-1.5 leading-relaxed">Analyzes telemetry logs via DuckDB SQL engine</p>
                        
                        {activeAgentNode === "telemetry" && (
                          <span className="absolute -top-2.5 left-1/2 -translate-x-1/2 px-2 py-0.5 rounded bg-indigo-500 text-white text-[8px] font-bold uppercase tracking-wider animate-bounce">
                            Active
                          </span>
                        )}
                      </div>

                      {/* Arrow 1 */}
                      <div className="col-span-1 flex flex-col items-center justify-center">
                        <div className="h-0.5 w-full bg-[#1f293d] relative overflow-hidden">
                          {(activeAgentNode === "telemetry" || activeAgentNode === "repository" || activeAgentNode === "coordinator") && (
                            <div className="animate-slide-path" />
                          )}
                        </div>
                        <span className="text-[8px] text-slate-500 mt-2 font-mono uppercase tracking-wider text-center">Identifies Bottlenecks</span>
                      </div>

                      {/* Node 2: Repository Specialist */}
                      <div className={`col-span-1 border p-5 rounded-2xl text-center transition-all duration-500 relative bg-[#111726] ${
                        activeAgentNode === "repository" 
                          ? "border-purple-500 shadow-[0_0_15px_rgba(168,85,247,0.25)] ring-1 ring-purple-500" 
                          : "border-[#1f293d]"
                      }`}>
                        <div className={`w-10 h-10 rounded-xl mx-auto flex items-center justify-center mb-3 transition-colors duration-300 ${
                          activeAgentNode === "repository" ? "bg-purple-500 text-white animate-pulse" : "bg-purple-500/10 text-purple-400"
                        }`}>
                          <Code2 className="w-5 h-5" />
                        </div>
                        <h5 className="font-bold text-xs text-slate-200">Repository Specialist</h5>
                        <p className="text-[10px] text-slate-500 mt-1.5 leading-relaxed">Indexes code AST and runs Qdrant semantic queries</p>
                        
                        {activeAgentNode === "repository" && (
                          <span className="absolute -top-2.5 left-1/2 -translate-x-1/2 px-2 py-0.5 rounded bg-purple-500 text-white text-[8px] font-bold uppercase tracking-wider animate-bounce">
                            Active
                          </span>
                        )}
                      </div>

                      {/* Arrow 2 */}
                      <div className="col-span-1 flex flex-col items-center justify-center">
                        <div className="h-0.5 w-full bg-[#1f293d] relative overflow-hidden">
                          {(activeAgentNode === "repository" || activeAgentNode === "coordinator") && (
                            <div className="animate-slide-path" />
                          )}
                        </div>
                        <span className="text-[8px] text-slate-500 mt-2 font-mono uppercase tracking-wider text-center">Locates Code</span>
                      </div>

                      {/* Node 3: Coordinator Specialist */}
                      <div className={`col-span-1 border p-5 rounded-2xl text-center transition-all duration-500 relative bg-[#111726] ${
                        activeAgentNode === "coordinator" 
                          ? "border-indigo-500 shadow-[0_0_15px_rgba(99,102,241,0.25)] ring-1 ring-indigo-500" 
                          : "border-[#1f293d]"
                      }`}>
                        <div className={`w-10 h-10 rounded-xl mx-auto flex items-center justify-center mb-3 transition-colors duration-300 ${
                          activeAgentNode === "coordinator" ? "bg-indigo-500 text-white animate-pulse" : "bg-indigo-500/10 text-indigo-400"
                        }`}>
                          <Sparkles className="w-5 h-5" />
                        </div>
                        <h5 className="font-bold text-xs text-slate-200">Coordinator Specialist</h5>
                        <p className="text-[10px] text-slate-500 mt-1.5 leading-relaxed">Synthesizes LLM patch drafts and validates sandboxes</p>
                        
                        {activeAgentNode === "coordinator" && (
                          <span className="absolute -top-2.5 left-1/2 -translate-x-1/2 px-2 py-0.5 rounded bg-indigo-500 text-white text-[8px] font-bold uppercase tracking-wider animate-bounce">
                            Active
                          </span>
                        )}
                      </div>

                    </div>
                  </div>

                  {/* Terminal Console Panel */}
                  <div className="bg-[#050812] border border-[#1f293d] rounded-2xl overflow-hidden flex flex-col h-[320px]">
                    
                    {/* Console Header */}
                    <div className="bg-[#111827] border-b border-[#1f293d] px-6 py-3.5 flex justify-between items-center">
                      <div className="flex items-center gap-2">
                        <span className="w-2.5 h-2.5 rounded-full bg-rose-500" />
                        <span className="w-2.5 h-2.5 rounded-full bg-amber-500" />
                        <span className="w-2.5 h-2.5 rounded-full bg-emerald-500" />
                        <span className="text-xs text-slate-400 font-semibold ml-2 font-mono">langgraph_agent_logs.sh</span>
                      </div>
                      <span className="text-[10px] text-indigo-400 font-mono tracking-wider font-bold uppercase">
                        {runningAgent ? "Stream active" : "Console Idle"}
                      </span>
                    </div>

                    {/* Terminal Lines */}
                    <div className="flex-1 p-6 font-mono text-xs text-slate-400 space-y-2 overflow-y-auto max-h-[260px] whitespace-pre-wrap select-all">
                      {agentLogs.length === 0 ? (
                        <div className="text-slate-600 italic">No agent execution history. Trigger the pipeline to begin.</div>
                      ) : (
                        agentLogs.map((log, idx) => (
                          <div key={idx} className="flex gap-2">
                            <span className="text-indigo-500 select-none">&gt;</span>
                            <span className={log.startsWith('[ERROR]') ? 'text-rose-400' : log.includes('created suggestions') ? 'text-emerald-400' : 'text-slate-300'}>
                              {log}
                            </span>
                          </div>
                        ))
                      )}
                    </div>

                  </div>

                </div>

              </div>
            );
          })()}

        </div>
      </main>
    </div>
  );
}
