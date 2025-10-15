import React from 'react'

const About = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-500 via-purple-600 to-purple-800 p-8">
      <div className="max-w-6xl mx-auto">
        <div className="bg-white/95 backdrop-blur-lg rounded-3xl shadow-2xl p-8 mb-8">
          <h1 className="text-4xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent mb-6">
            🏥 About HealthPulse AI
          </h1>
          <p className="text-gray-600 text-lg leading-relaxed">
            HealthPulse AI is an advanced healthcare management system that leverages artificial intelligence 
            to predict patient surges, optimize resource allocation, and provide intelligent recommendations 
            for hospital operations.
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
          <div className="bg-white/95 backdrop-blur-lg rounded-2xl shadow-xl p-8">
            <h2 className="text-2xl font-bold text-gray-800 mb-6 flex items-center gap-3">
              🎯 Our Mission
            </h2>
            <p className="text-gray-600 leading-relaxed mb-4">
              To revolutionize healthcare management through intelligent prediction systems that help hospitals 
              prepare for patient surges, optimize staffing, and ensure the best possible patient care.
            </p>
            <p className="text-gray-600 leading-relaxed">
              We believe that predictive analytics can save lives by enabling proactive healthcare management 
              and reducing the strain on medical facilities during peak demand periods.
            </p>
          </div>

          <div className="bg-white/95 backdrop-blur-lg rounded-2xl shadow-xl p-8">
            <h2 className="text-2xl font-bold text-gray-800 mb-6 flex items-center gap-3">
              ⚡ Key Features
            </h2>
            <div className="space-y-4">
              <div className="flex items-start gap-3">
                <span className="text-blue-500 font-bold text-lg">•</span>
                <div>
                  <div className="font-semibold text-gray-800">Patient Surge Prediction</div>
                  <div className="text-gray-600 text-sm">AI-powered forecasting of patient influx</div>
                </div>
              </div>
              <div className="flex items-start gap-3">
                <span className="text-purple-500 font-bold text-lg">•</span>
                <div>
                  <div className="font-semibold text-gray-800">Resource Optimization</div>
                  <div className="text-gray-600 text-sm">Smart allocation of staff and equipment</div>
                </div>
              </div>
              <div className="flex items-start gap-3">
                <span className="text-green-500 font-bold text-lg">•</span>
                <div>
                  <div className="font-semibold text-gray-800">Real-time Analytics</div>
                  <div className="text-gray-600 text-sm">Live monitoring and insights</div>
                </div>
              </div>
              <div className="flex items-start gap-3">
                <span className="text-red-500 font-bold text-lg">•</span>
                <div>
                  <div className="font-semibold text-gray-800">Intelligent Assistant</div>
                  <div className="text-gray-600 text-sm">AI chat for operational guidance</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div className="bg-white/95 backdrop-blur-lg rounded-2xl shadow-xl p-8 mb-8">
          <h2 className="text-2xl font-bold text-gray-800 mb-6 flex items-center gap-3">
            🛠️ Technology Stack
          </h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            <div className="text-center p-4 bg-gradient-to-br from-blue-50 to-blue-100 rounded-xl">
              <div className="text-3xl mb-2">🤖</div>
              <div className="font-semibold text-gray-800">LangGraph</div>
              <div className="text-sm text-gray-600">AI Workflows</div>
            </div>
            <div className="text-center p-4 bg-gradient-to-br from-green-50 to-green-100 rounded-xl">
              <div className="text-3xl mb-2">⚡</div>
              <div className="font-semibold text-gray-800">FastAPI</div>
              <div className="text-sm text-gray-600">Backend API</div>
            </div>
            <div className="text-center p-4 bg-gradient-to-br from-purple-50 to-purple-100 rounded-xl">
              <div className="text-3xl mb-2">⚛️</div>
              <div className="font-semibold text-gray-800">React</div>
              <div className="text-sm text-gray-600">Frontend UI</div>
            </div>
            <div className="text-center p-4 bg-gradient-to-br from-orange-50 to-orange-100 rounded-xl">
              <div className="text-3xl mb-2">🎨</div>
              <div className="font-semibold text-gray-800">Tailwind</div>
              <div className="text-sm text-gray-600">CSS Framework</div>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          <div className="bg-white/95 backdrop-blur-lg rounded-2xl shadow-xl p-8">
            <h2 className="text-2xl font-bold text-gray-800 mb-6 flex items-center gap-3">
              🎓 How It Works
            </h2>
            <div className="space-y-4">
              <div className="flex items-start gap-4">
                <div className="w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center text-white font-bold text-sm">
                  1
                </div>
                <div>
                  <div className="font-semibold text-gray-800">Data Collection</div>
                  <div className="text-gray-600 text-sm">System gathers hospital and regional health data</div>
                </div>
              </div>
              <div className="flex items-start gap-4">
                <div className="w-8 h-8 bg-purple-500 rounded-full flex items-center justify-center text-white font-bold text-sm">
                  2
                </div>
                <div>
                  <div className="font-semibold text-gray-800">AI Analysis</div>
                  <div className="text-gray-600 text-sm">Advanced algorithms predict patient trends</div>
                </div>
              </div>
              <div className="flex items-start gap-4">
                <div className="w-8 h-8 bg-green-500 rounded-full flex items-center justify-center text-white font-bold text-sm">
                  3
                </div>
                <div>
                  <div className="font-semibold text-gray-800">Recommendations</div>
                  <div className="text-gray-600 text-sm">System provides actionable insights</div>
                </div>
              </div>
            </div>
          </div>

          <div className="bg-white/95 backdrop-blur-lg rounded-2xl shadow-xl p-8">
            <h2 className="text-2xl font-bold text-gray-800 mb-6 flex items-center gap-3">
              📊 Impact Metrics
            </h2>
            <div className="space-y-4">
              <div className="flex justify-between items-center p-3 bg-blue-50 rounded-lg">
                <span className="text-gray-700">Hospitals Served</span>
                <span className="text-2xl font-bold text-blue-600">500+</span>
              </div>
              <div className="flex justify-between items-center p-3 bg-green-50 rounded-lg">
                <span className="text-gray-700">Predictions Made</span>
                <span className="text-2xl font-bold text-green-600">10K+</span>
              </div>
              <div className="flex justify-between items-center p-3 bg-purple-50 rounded-lg">
                <span className="text-gray-700">Accuracy Rate</span>
                <span className="text-2xl font-bold text-purple-600">94%</span>
              </div>
              <div className="flex justify-between items-center p-3 bg-orange-50 rounded-lg">
                <span className="text-gray-700">Response Time</span>
                <span className="text-2xl font-bold text-orange-600">&lt;2s</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default About