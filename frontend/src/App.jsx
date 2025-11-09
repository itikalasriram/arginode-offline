import React, { useState } from 'react';
import LiveDashboard from './components/LiveDashboard';
import History from './components/History';

function App() {
  const [tab, setTab] = useState('dashboard');

  return (
    <div className="min-h-screen pb-12 bg-slate-900 text-white font-sans">
      <nav className="bg-slate-950 border-b border-slate-800 p-4 sticky top-0 z-50 shadow-md">
        <div className="max-w-6xl mx-auto flex justify-between items-center">
            <h1 className="text-2xl font-black tracking-tighter text-transparent bg-clip-text bg-gradient-to-r from-green-400 to-blue-500">
                ARGINODE <span className="text-xs text-slate-500 font-mono">OFFLINE</span>
            </h1>
            <div className="flex space-x-1 bg-slate-900 p-1 rounded-lg border border-slate-800">
                <button 
                    onClick={() => setTab('dashboard')}
                    className={`px-4 py-2 rounded-md font-semibold text-sm transition-all ${tab === 'dashboard' ? 'bg-green-500 text-slate-900' : 'text-slate-400 hover:text-white'}`}
                >
                    🚀 Live Dashboard
                </button>
                <button 
                    onClick={() => setTab('history')}
                    className={`px-4 py-2 rounded-md font-semibold text-sm transition-all ${tab === 'history' ? 'bg-blue-500 text-slate-900' : 'text-slate-400 hover:text-white'}`}
                >
                    📜 History
                </button>
            </div>
        </div>
      </nav>

      <main className="max-w-6xl mx-auto mt-8 px-4">
          {tab === 'dashboard' ? <LiveDashboard /> : <History />}
      </main>
    </div>
  );
}

export default App;

