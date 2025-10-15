import React from 'react'

const Analytics = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-500 via-purple-600 to-purple-800 p-8">
      <div className="max-w-6xl mx-auto">
        <div className="bg-white/95 backdrop-blur-lg rounded-3xl shadow-2xl p-8 mb-8">
          <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent mb-6">
            📊 System Analytics
          </h1>
          <p className="text-gray-600 text-lg mb-8">
            Real-time insights into HealthPulse AI performance and system metrics
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
          <div className="bg-white/95 backdrop-blur-lg rounded-2xl shadow-xl p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-bold text-gray-800">Total Predictions</h3>
              <span className="text-3xl">🎯</span>
            </div>
            <div className="text-3xl font-bold text-blue-600 mb-2">2,847</div>
            <div className="text-sm text-green-600 flex items-center gap-1">
              <span>↗️</span> +12% from last week
            </div>
          </div>

          <div className="bg-white/95 backdrop-blur-lg rounded-2xl shadow-xl p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-bold text-gray-800">Active Sessions</h3>
              <span className="text-3xl">👥</span>
            </div>
            <div className="text-3xl font-bold text-purple-600 mb-2">156</div>
            <div className="text-sm text-green-600 flex items-center gap-1">
              <span>↗️</span> +8% from yesterday
            </div>
          </div>

          <div className="bg-white/95 backdrop-blur-lg rounded-2xl shadow-xl p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-bold text-gray-800">Accuracy Rate</h3>
              <span className="text-3xl">🎯</span>
            </div>
            <div className="text-3xl font-bold text-green-600 mb-2">94.2%</div>
            <div className="text-sm text-green-600 flex items-center gap-1">
              <span>↗️</span> +2.1% improvement
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <div className="bg-white/95 backdrop-blur-lg rounded-2xl shadow-xl p-6">
            <h3 className="text-xl font-bold text-gray-800 mb-6">🏥 Hospital Distribution</h3>
            <div className="space-y-4">
              <div className="flex justify-between items-center">
                <span className="text-gray-700">Government Hospitals</span>
                <div className="flex items-center gap-2">
                  <div className="w-32 bg-gray-200 rounded-full h-3">
                    <div className="bg-blue-500 h-3 rounded-full" style={{width: '65%'}}></div>
                  </div>
                  <span className="text-sm font-semibold">65%</span>
                </div>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-gray-700">Private Hospitals</span>
                <div className="flex items-center gap-2">
                  <div className="w-32 bg-gray-200 rounded-full h-3">
                    <div className="bg-purple-500 h-3 rounded-full" style={{width: '28%'}}></div>
                  </div>
                  <span className="text-sm font-semibold">28%</span>
                </div>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-gray-700">Specialty Centers</span>
                <div className="flex items-center gap-2">
                  <div className="w-32 bg-gray-200 rounded-full h-3">
                    <div className="bg-green-500 h-3 rounded-full" style={{width: '7%'}}></div>
                  </div>
                  <span className="text-sm font-semibold">7%</span>
                </div>
              </div>
            </div>
          </div>

          <div className="bg-white/95 backdrop-blur-lg rounded-2xl shadow-xl p-6">
            <h3 className="text-xl font-bold text-gray-800 mb-6">⚡ System Performance</h3>
            <div className="space-y-4">
              <div className="flex justify-between items-center">
                <span className="text-gray-700">Response Time</span>
                <span className="text-green-600 font-semibold">1.2s avg</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-gray-700">API Uptime</span>
                <span className="text-green-600 font-semibold">99.9%</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-gray-700">Error Rate</span>
                <span className="text-green-600 font-semibold">0.1%</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-gray-700">Data Processing</span>
                <span className="text-blue-600 font-semibold">Real-time</span>
              </div>
            </div>
          </div>
        </div>

        <div className="mt-8 bg-white/95 backdrop-blur-lg rounded-2xl shadow-xl p-6">
          <h3 className="text-xl font-bold text-gray-800 mb-6">📈 Recent Activity</h3>
          <div className="space-y-4">
            <div className="flex items-center gap-4 p-4 bg-blue-50 rounded-lg">
              <div className="w-10 h-10 bg-blue-500 rounded-full flex items-center justify-center text-white font-bold">
                🏥
              </div>
              <div className="flex-1">
                <div className="font-semibold text-gray-800">AIIMS Delhi - High surge prediction</div>
                <div className="text-sm text-gray-600">Predicted 450 patients for next 24h • 2 minutes ago</div>
              </div>
            </div>
            <div className="flex items-center gap-4 p-4 bg-green-50 rounded-lg">
              <div className="w-10 h-10 bg-green-500 rounded-full flex items-center justify-center text-white font-bold">
                ✅
              </div>
              <div className="flex-1">
                <div className="font-semibold text-gray-800">Apollo Mumbai - Analysis completed</div>
                <div className="text-sm text-gray-600">Staff recommendations generated • 5 minutes ago</div>
              </div>
            </div>
            <div className="flex items-center gap-4 p-4 bg-purple-50 rounded-lg">
              <div className="w-10 h-10 bg-purple-500 rounded-full flex items-center justify-center text-white font-bold">
                💬
              </div>
              <div className="flex-1">
                <div className="font-semibold text-gray-800">Max Hospital - Chat session active</div>
                <div className="text-sm text-gray-600">Equipment availability query • 8 minutes ago</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Analytics