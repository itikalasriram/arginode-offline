import React, { useState, useEffect } from 'react';
import axios from 'axios';
import AnimatedResult from './AnimatedResult';
import { motion, AnimatePresence } from 'framer-motion';

const LiveDashboard = () => {
  const [result, setResult] = useState(null);
  const [lastTimestamp, setLastTimestamp] = useState(null);
  const [isConnected, setIsConnected] = useState(false);

  // --- POLLING MECHANISM ---
  useEffect(() => {
    // Check immediately on load
    checkForNewData();
    // Then check every 2 seconds
    const interval = setInterval(checkForNewData, 2000);
    return () => clearInterval(interval);
  }, [lastTimestamp]);

  const checkForNewData = async () => {
      try {
          // Hit the new endpoint you created in Step 2.5
          const res = await axios.get('http://localhost:8000/latest');
          setIsConnected(true);
          
          // Check if data exists and if it's newer than what we currently show
          if (res.data && res.data.timestamp && res.data.timestamp !== lastTimestamp) {
              console.log("🚀 New IoT data detected!", res.data);
              setResult(res.data);
              setLastTimestamp(res.data.timestamp);
          }
      } catch (error) {
          setIsConnected(false);
          // Only log connection errors occasionally to avoid console spam
          if (Math.random() > 0.8) console.warn("Backend unreachable. Is server running?");
      }
  };

  return (
    <div className="max-w-4xl mx-auto">
        {/* Connection Status Banner */}
        <div className={`transition-colors duration-500 p-3 text-center text-xs font-bold uppercase tracking-widest rounded-t-2xl flex items-center justify-center gap-2 ${isConnected ? 'bg-green-500/10 text-green-400 border-t border-x border-green-500/20' : 'bg-red-500/10 text-red-400 border-t border-x border-red-500/20'}`}>
            <div className={`h-2 w-2 rounded-full ${isConnected ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`}></div>
            {isConnected ? 'System Online • Listening for Sensors' : 'OFFLINE • RECONNECTING TO SERVER...'}
        </div>

        <div className="bg-slate-800/50 p-8 rounded-b-2xl shadow-2xl min-h-[600px] flex flex-col border border-slate-700 backdrop-blur-sm">
            
            {/* STATE 1: Waiting for first data */}
            {!result && isConnected && (
                 <div className="flex-1 flex flex-col items-center justify-center text-center space-y-8 opacity-70">
                     <div className="relative flex justify-center items-center">
                         <div className="animate-ping absolute inline-flex h-32 w-32 rounded-full bg-green-400 opacity-10"></div>
                         <div className="relative inline-flex rounded-full h-20 w-20 bg-slate-900 border-2 border-green-500/50 items-center justify-center text-4xl shadow-xl">
                             📡
                         </div>
                     </div>
                     <div>
                        <h2 className="text-3xl font-bold text-slate-200 mb-2">Waiting for Input...</h2>
                        <p className="text-slate-400 max-w-md mx-auto">Connect your ESP32 or run the ingestion script to send the first reading.</p>
                     </div>
                 </div>
            )}

            {/* STATE 2: Disconnected */}
            {!isConnected && !result && (
                <div className="flex-1 flex flex-col items-center justify-center text-slate-500">
                    <p className="text-xl">⚠️ Backend Not Reachable</p>
                    <p className="text-sm mt-2">Ensure <code className="bg-slate-900 px-2 py-1 rounded">python -m server.main</code> is running.</p>
                </div>
            )}

            {/* STATE 3: Showing Result */}
            <AnimatePresence mode='wait'>
                {result && (
                    <motion.div
                        key={result.timestamp} // Unique key forces re-render animation on new data
                        initial={{ opacity: 0, y: 20, scale: 0.95 }}
                        animate={{ opacity: 1, y: 0, scale: 1 }}
                        exit={{ opacity: 0, scale: 1.05 }}
                        transition={{ duration: 0.5, type: "spring" }}
                        className="w-full"
                    >
                        <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-6 gap-4">
                            <div>
                                <h3 className="text-slate-400 text-sm uppercase font-bold tracking-wider">Latest Scan</h3>
                                <p className="text-white text-2xl font-semibold">{new Date(result.timestamp).toLocaleTimeString()}</p>
                            </div>
                            <div className="bg-blue-500/20 text-blue-300 px-4 py-2 rounded-lg border border-blue-500/30 flex items-center gap-2">
                                📍 <span className="font-mono">{result.place_name}</span>
                            </div>
                        </div>
                        
                        {/* The 3D Result Component */}
                        <AnimatedResult result={result} />

                        {/* Raw Data Peek (Optional, good for debugging hardware) */}
                        <details className="mt-6 text-slate-500 text-xs cursor-pointer">
                            <summary className="hover:text-slate-300 transition-colors">Show Raw Sensor Values</summary>
                            <div className="grid grid-cols-4 gap-2 mt-3 p-4 bg-slate-900 rounded-lg font-mono">
                                {Object.entries(result.input_data || {}).map(([k,v]) => {
                                   if (typeof v === 'number') return <div key={k}>{k}: <span className="text-green-400">{v}</span></div>
                                   return null;
                                })}
                            </div>
                        </details>
                    </motion.div>
                )}
            </AnimatePresence>
        </div>
    </div>
  );
};

export default LiveDashboard;