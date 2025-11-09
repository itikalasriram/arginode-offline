import React, { useEffect, useState } from 'react';
import axios from 'axios';

const OfflineMap = ({ data }) => {
    if (!data || data.length === 0) return <div className="h-64 bg-slate-900 flex items-center justify-center text-slate-500 rounded-xl border border-slate-800">No GPS Data</div>;

    const lats = data.map(p => p.latitude);
    const lons = data.map(p => p.longitude);
    const minLat = Math.min(...lats), maxLat = Math.max(...lats);
    const minLon = Math.min(...lons), maxLon = Math.max(...lons);
    const latRange = maxLat - minLat || 0.001;
    const lonRange = maxLon - minLon || 0.001;

    return (
        <div className="bg-slate-900 p-4 rounded-xl border border-slate-800">
            <h4 className="text-slate-400 text-xs font-mono mb-3 uppercase tracking-widest">📍 Offline GPS Plotter</h4>
            <svg width="100%" height="300" viewBox="0 0 100 100" className="bg-slate-950 rounded-lg border border-slate-800">
                {data.map((p, i) => {
                    const x = ((p.longitude - minLon) / lonRange) * 80 + 10;
                    const y = 100 - (((p.latitude - minLat) / latRange) * 80 + 10);
                    return <circle key={i} cx={x} cy={y} r={i===0?4:2} fill={i===0?"#4ADE80":"white"} opacity={i===0?1:0.5} />
                })}
            </svg>
        </div>
    );
};

const History = () => {
  const [history, setHistory] = useState([]);
  const [area, setArea] = useState(0);

  useEffect(() => {
      axios.get('http://localhost:8000/history').then(res => {
          setHistory(res.data.reverse());
          if(res.data.length >= 3) {
              axios.post('http://localhost:8000/calculate_area', { 
                  coordinates: res.data.map(d => [d.latitude, d.longitude]) 
              }).then(r => setArea(r.data.area_acres));
          }
      }).catch(e => console.error(e));
  }, []);

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="space-y-6">
            <div className="bg-slate-800 p-6 rounded-xl border-l-4 border-green-500">
                <h2 className="text-xl font-bold text-white">📊 Summary</h2>
                <div className="mt-4 flex justify-between">
                    <div><span className="text-4xl text-green-400">{history.length}</span> <span className="text-slate-400">Scans</span></div>
                    <div><span className="text-4xl text-blue-400">{area}</span> <span className="text-slate-400">Acres</span></div>
                </div>
            </div>
            <OfflineMap data={history} />
        </div>
        <div className="lg:col-span-2 bg-slate-800 p-6 rounded-xl max-h-[80vh] overflow-y-auto">
            <h2 className="text-2xl font-bold mb-6 sticky top-0 bg-slate-800 pb-4">🕒 Activity Log</h2>
            <div className="space-y-4">
                {history.map((item, idx) => (
                    <div key={idx} className="p-4 bg-slate-700/50 rounded-lg flex justify-between hover:bg-slate-700">
                        <div>
                            <span className="text-lg font-bold text-green-300">{item.predicted_crop.toUpperCase()}</span>
                            <p className="text-white">{item.place_name}</p>
                            <p className="text-xs text-slate-400">{new Date(item.timestamp).toLocaleString()}</p>
                        </div>
                        <div className="text-right text-xs font-mono text-slate-500">
                            <div>{item.latitude.toFixed(4)} N</div><div>{item.longitude.toFixed(4)} E</div>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    </div>
  );
};

export default History;