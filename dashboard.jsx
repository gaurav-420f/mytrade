import React from 'react';

const Dashboard = () => {
  return (
    <div className="min-h-screen bg-gray-950 text-white p-6 font-mono">
      <h1 className="text-2xl font-bold mb-6 border-b border-gray-800 pb-2">Market Sentiment Dashboard</h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left: Visualization Flow (Sankey-like) */}
        <div className="lg:col-span-1 bg-gray-900 p-4 rounded-lg border border-gray-800">
          <h2 className="text-sm text-gray-400 mb-4">Volume Flow Analysis</h2>
          <div className="h-96 flex items-center justify-center border border-gray-800 border-dashed text-gray-600">
            [Visual Flow Placeholder]
          </div>
        </div>

        {/* Center: List of Build-ups */}
        <div className="lg:col-span-1 space-y-4">
          <h2 className="text-sm text-gray-400">Stock Build-up List</h2>
          {[...Array(4)].map((_, i) => (
            <div key={i} className="p-3 bg-gray-900 border border-gray-800 rounded text-xs text-green-400">
              LONG BUILD-UP | STOCK {i+1} | +2.4%
            </div>
          ))}
          {[...Array(4)].map((_, i) => (
            <div key={i} className="p-3 bg-gray-900 border border-gray-800 rounded text-xs text-red-400">
              SHORT BUILD-UP | STOCK {i+5} | -1.8%
            </div>
          ))}
        </div>

        {/* Right: Detailed Bull/Bear Cards */}
        <div className="lg:col-span-1 space-y-4">
          <h2 className="text-sm text-gray-400">Trading Signal Zones</h2>

          {/* Bull Card */}
          <div className="p-4 bg-green-950/20 border border-green-900 rounded-lg">
            <div className="flex justify-between items-center mb-2">
              <span className="font-bold text-green-500">BULL</span>
              <span className="text-xs text-gray-400">LONG BUILD-UP</span>
            </div>
            <div className="h-16 bg-gray-950 rounded flex items-center justify-center text-xs text-gray-500 mb-2">
              [Chart Placeholder]
            </div>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div className="text-gray-400">S1: 1200</div>
              <div className="text-gray-400">R1: 1250</div>
            </div>
          </div>

          {/* Bear Card */}
          <div className="p-4 bg-red-950/20 border border-red-900 rounded-lg">
            <div className="flex justify-between items-center mb-2">
              <span className="font-bold text-red-500">BEAR</span>
              <span className="text-xs text-gray-400">SHORT BUILD-UP</span>
            </div>
            <div className="h-16 bg-gray-950 rounded flex items-center justify-center text-xs text-gray-500 mb-2">
              [Chart Placeholder]
            </div>
            <div className="grid grid-cols-2 gap-2 text-xs">
              <div className="text-gray-400">S1: 900</div>
              <div className="text-gray-400">R1: 850</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
