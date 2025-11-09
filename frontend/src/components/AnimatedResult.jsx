import React from 'react';
import { motion } from 'framer-motion';

// A helper to pick a clean emoji for the crop
const getCropIcon = (cropName) => {
    const name = cropName.toLowerCase();
    if (name.includes('rice')) return '🌾';
    if (name.includes('maize') || name.includes('corn')) return '🌽';
    if (name.includes('banana')) return '🍌';
    if (name.includes('potato')) return '🥔';
    if (name.includes('coffee')) return '☕';
    if (name.includes('coconut')) return '🥥';
    if (name.includes('grapes')) return '🍇';
    if (name.includes('apple')) return '🍎';
    if (name.includes('cotton')) return '☁️';
    if (name.includes('jute')) return '🌿';
    if (name.includes('wheat')) return '🌾';
    if (name.includes('tea')) return '🍵';
    if (name.includes('pulses')) return '🌱';
    if (name.includes('mulberry')) return '🍃';
    if (name.includes('sugarcane')) return '🎋';
    return '🌱'; // Default
};

// Animation variants for Framer Motion
const cardVariants = {
    hidden: { opacity: 0, y: 50, scale: 0.95 },
    visible: {
        opacity: 1, y: 0, scale: 1,
        transition: {
            type: 'spring',
            stiffness: 100,
            damping: 20,
            // This makes the child elements animate in one by one
            staggerChildren: 0.1 
        }
    }
};

const itemVariants = {
    hidden: { opacity: 0, x: -20 },
    visible: { opacity: 1, x: 0, transition: { type: 'spring', stiffness: 100 } }
};

const AnimatedResult = ({ result }) => {
    if (!result) return null;

    return (
        <motion.div
            // This key is CRUCIAL. It tells React to re-animate
            // every time a new timestamp arrives.
            key={result.timestamp} 
            variants={cardVariants}
            initial="hidden"
            animate="visible"
            className="w-full bg-slate-800 rounded-2xl overflow-hidden relative border-2 border-green-500/50 shadow-2xl mt-4 backdrop-blur-sm"
        >
            {/* Main Result Header */}
            <motion.div variants={itemVariants} className="p-8 bg-slate-900/50 border-b border-slate-700 flex items-center gap-6">
                <div className="text-8xl">{getCropIcon(result.predicted_crop)}</div>
                <div>
                    <div className="text-slate-400 text-sm uppercase tracking-widest">Recommended Crop</div>
                    <div className="text-6xl font-black text-green-400 uppercase tracking-tighter">{result.predicted_crop}</div>
                    <div className="text-slate-300 font-mono text-lg mt-1">
                        AI Confidence: <span className="font-bold text-white">{(result.confidence * 100).toFixed(0)}%</span>
                    </div>
                </div>
            </motion.div>

            {/* Details Section */}
            <motion.div className="p-8 grid grid-cols-1 md:grid-cols-2 gap-8">
                {/* Fertilizer Card */}
                <motion.div variants={itemVariants} className="bg-slate-800/70 p-6 rounded-xl border border-yellow-500/20 shadow-lg">
                    <h3 className="text-2xl font-bold text-yellow-300 mb-3 flex items-center gap-2">
                        <span className="text-3xl">🧴</span> Recommended Fertilizer
                    </h3>
                    <p className="text-white text-lg leading-relaxed">{result.fertilizer}</p>
                </motion.div>

                {/* Disease Card */}
                <motion.div variants={itemVariants} className="bg-slate-800/70 p-6 rounded-xl border border-red-500/20 shadow-lg">
                    <h3 className="text-2xl font-bold text-red-300 mb-3 flex items-center gap-2">
                        <span className="text-3xl">⚠️</span> Disease Watchlist
                    </h3>
                    <ul className="list-disc list-inside text-slate-200 space-y-2 text-lg">
                        {result.disease_alerts.map((alert, idx) => (
                            <li key={idx}>{alert}</li>
                        ))}
                    </ul>
                </motion.div>
            </motion.div>
        </motion.div>
    );
};

export default AnimatedResult;