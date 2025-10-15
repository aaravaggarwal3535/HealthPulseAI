import React, { useState, useEffect } from 'react'
import { apiHelpers } from '../api.js'

const Dashboard = () => {
  const [hospitalName, setHospitalName] = useState('')
  const [analysis, setAnalysis] = useState(null)
  const [analysisComplete, setAnalysisComplete] = useState(false)
  const [loading, setLoading] = useState(false)
  const [sessionId, setSessionId] = useState(null)
  const [chatMessages, setChatMessages] = useState([])
  const [currentMessage, setCurrentMessage] = useState('')
  const [apiStatus, setApiStatus] = useState('checking')

  useEffect(() => {
    const checkApiConnection = async () => {
      try {
        const isHealthy = await apiHelpers.checkHealth()
        setApiStatus(isHealthy ? 'connected' : 'error')
      } catch (error) {
        console.error('API health check failed:', error)
        setApiStatus('error')
      }
    }

    checkApiConnection()
    const interval = setInterval(checkApiConnection, 30000)
    return () => clearInterval(interval)
  }, [])

  const analyzeHospitalAction = async () => {
    if (!hospitalName.trim()) return

    setLoading(true)
    try {
      const result = await apiHelpers.analyzeHospital(hospitalName)
      console.log('Analysis result:', result)
      
      setAnalysis(result)
      setSessionId(result.session_id)
      setAnalysisComplete(true)
      setChatMessages([])
    } catch (error) {
      console.error('Analysis error:', error)
      alert('Failed to analyze hospital. Please check if the server is running.')
    } finally {
      setLoading(false)
    }
  }

  const sendMessage = async () => {
    if (!currentMessage.trim() || !sessionId) return

    const userMessage = {
      type: 'user',
      content: currentMessage,
      timestamp: new Date().toLocaleTimeString()
    }

    setChatMessages(prev => [...prev, userMessage])
    setCurrentMessage('')
    setLoading(true)

    try {
      console.log('Sending chat message:', {
        sessionId,
        message: currentMessage,
        hospitalName: analysis?.hospital_name || hospitalName
      })
      const response = await apiHelpers.sendChatMessage(sessionId, currentMessage, analysis?.hospital_name || hospitalName)
      console.log('Chat response:', response)

      const aiMessage = {
        type: 'ai',
        content: response.response,
        timestamp: new Date().toLocaleTimeString()
      }

      setChatMessages(prev => [...prev, aiMessage])
    } catch (error) {
      console.error('Chat error:', error)
      const errorMessage = {
        type: 'error',
        content: 'Sorry, I encountered an error processing your message. Please try again.',
        timestamp: new Date().toLocaleTimeString()
      }
      setChatMessages(prev => [...prev, errorMessage])
    } finally {
      setLoading(false)
    }
  }

  const resetSession = () => {
    setAnalysisComplete(false)
    setAnalysis(null)
    setSessionId(null)
    setChatMessages([])
    setHospitalName('')
  }

  const handleKeyPress = (e, action) => {
    if (e.key === 'Enter') {
      action()
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-500 via-purple-600 to-purple-800">
      <header className="bg-white/95 backdrop-blur-lg border-b border-white/20 shadow-xl">
        <div className="max-w-6xl mx-auto px-4 py-8 text-center">
          <h1 className="text-4xl font-extrabold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent mb-2">
            Hospital Patient Surge Prediction
          </h1>
          <p className="text-gray-600 text-lg mb-4">
            AI-powered healthcare management and predictive analytics
          </p>
          <div className="flex items-center justify-center gap-2 text-sm text-gray-500">
            <span className={`w-2.5 h-2.5 rounded-full ${
              apiStatus === 'connected' ? 'bg-green-500 shadow-lg shadow-green-500/50' :
              apiStatus === 'error' ? 'bg-red-500 shadow-lg shadow-red-500/50' :
              'bg-orange-500 animate-pulse'
            }`}></span>
            {apiStatus === 'connected' ? 'API Connected' : 
             apiStatus === 'error' ? 'API Connection Failed' : 
             'Checking API Connection...'}
          </div>
        </div>
      </header>

      <main className="flex-1 p-8 max-w-7xl mx-auto w-full">
        {!analysisComplete ? (
          <div className="flex justify-center items-center min-h-[60vh]">
            <div className="bg-white/95 backdrop-blur-lg rounded-3xl shadow-2xl p-12 text-center max-w-2xl w-full">
              <h2 className="text-3xl font-bold text-gray-800 mb-4">🔍 Hospital Analysis</h2>
              <p className="text-gray-600 mb-8 text-lg leading-relaxed">
                Enter a hospital name to get AI-powered surge predictions and management insights.
              </p>
              
              <div className="flex flex-col sm:flex-row gap-4 mb-6">
                <input
                  type="text"
                  value={hospitalName}
                  onChange={(e) => setHospitalName(e.target.value)}
                  placeholder="Enter hospital name (e.g., 'AIIMS Delhi', 'Apollo Mumbai')"
                  className="flex-1 px-6 py-4 border-2 border-gray-200 rounded-xl text-lg focus:outline-none focus:border-blue-500 focus:ring-4 focus:ring-blue-500/10 transition-all duration-300 bg-white/90 disabled:opacity-60 disabled:cursor-not-allowed"
                  onKeyPress={(e) => handleKeyPress(e, analyzeHospitalAction)}
                  disabled={loading || apiStatus !== 'connected'}
                />
                <button 
                  onClick={analyzeHospitalAction}
                  disabled={loading || !hospitalName.trim() || apiStatus !== 'connected'}
                  className="px-8 py-4 bg-gradient-to-r from-blue-500 to-purple-600 text-white font-semibold rounded-xl hover:shadow-lg hover:shadow-blue-500/25 transform hover:-translate-y-0.5 transition-all duration-300 disabled:opacity-60 disabled:cursor-not-allowed disabled:transform-none flex items-center justify-center gap-2 text-lg"
                >
                  {loading ? (
                    <>🔄 Analyzing...</>
                  ) : (
                    <>📊 Analyze Hospital</>
                  )}
                </button>
              </div>
              
              {apiStatus === 'error' && (
                <div className="bg-red-50 border-l-4 border-red-500 text-red-700 p-4 rounded-lg">
                  ⚠️ Cannot connect to API server. Please ensure the FastAPI server is running on http://127.0.0.1:8000
                </div>
              )}
            </div>
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 items-start">
            <div className="bg-white/95 backdrop-blur-lg rounded-3xl shadow-2xl p-8">
              <h2 className="text-2xl font-bold text-gray-800 mb-6">📋 Analysis Results</h2>
              <div className="space-y-6">
                <div>
                  <h3 className="text-2xl font-bold text-gray-800 mb-1">🏥 {analysis.hospital_name}</h3>
                  <p className="text-gray-600 mb-4">📍 {analysis.location}</p>
                </div>
                
                <div className="bg-gradient-to-r from-gray-50 to-gray-100 rounded-2xl p-6">
                  <div className="flex justify-between items-center py-2">
                    <span className="font-semibold text-gray-700">Predicted Patients:</span>
                    <span className="text-2xl font-bold text-red-600">{analysis.predicted_patients}</span>
                  </div>
                  <div className="flex justify-between items-center py-2">
                    <span className="font-semibold text-gray-700">Status:</span>
                    <span className="font-semibold text-green-600 capitalize">{analysis.status}</span>
                  </div>
                </div>
                
                <div>
                  <h4 className="text-lg font-semibold text-gray-800 mb-4">🔍 Detailed Analysis:</h4>
                  <div className="bg-gray-50 rounded-2xl p-6 font-mono text-sm leading-relaxed whitespace-pre-wrap max-h-96 overflow-y-auto border border-gray-200">
                    {analysis.analysis
                      .replace(/\*\*(.*?)\*\*/g, '$1')  // Remove **bold** formatting
                      .replace(/\*(.*?)\*/g, '$1')      // Remove *italic* formatting  
                      .replace(/#{1,6}\s*/g, '')        // Remove markdown headers
                      .replace(/`(.*?)`/g, '$1')        // Remove code backticks
                      .replace(/\[(.*?)\]\(.*?\)/g, '$1') // Remove markdown links, keep text
                    }
                  </div>
                </div>
              </div>
              
              <button 
                onClick={resetSession} 
                className="w-full mt-6 px-8 py-4 bg-gradient-to-r from-blue-500 to-purple-600 text-white font-semibold rounded-xl hover:shadow-lg hover:shadow-blue-500/25 transform hover:-translate-y-0.5 transition-all duration-300"
              >
                🔄 New Analysis
              </button>
            </div>

            <div className="bg-white/95 backdrop-blur-lg rounded-3xl shadow-2xl p-8">
              <h2 className="text-2xl font-bold text-gray-800 mb-2">💬 Management Assistant</h2>
              <p className="text-gray-600 mb-6 text-sm">
                Ask questions about staffing, equipment, patient management, or operational recommendations.
              </p>
              
              <div className="flex flex-col h-[600px]">
                <div className="flex-1 overflow-y-auto border border-gray-200 rounded-2xl p-4 mb-4 bg-gray-50">
                  {chatMessages.length === 0 ? (
                    <div className="text-center text-gray-500 p-8">
                      <p className="font-semibold mb-4">💡 Try asking:</p>
                      <div className="space-y-2 text-left max-w-md mx-auto">
                        <div className="bg-blue-50 border-l-4 border-blue-500 p-3 rounded text-sm">
                          "Which doctors should I contact for EMT problems?"
                        </div>
                        <div className="bg-blue-50 border-l-4 border-blue-500 p-3 rounded text-sm">
                          "What equipment do we have available?"
                        </div>
                        <div className="bg-blue-50 border-l-4 border-blue-500 p-3 rounded text-sm">
                          "How should we prepare for additional patients?"
                        </div>
                        <div className="bg-blue-50 border-l-4 border-blue-500 p-3 rounded text-sm">
                          "Show me available staff for emergency shifts"
                        </div>
                      </div>
                    </div>
                  ) : (
                    <div className="space-y-4">
                      {chatMessages.map((message, index) => (
                        <div key={index} className={`p-4 rounded-2xl max-w-full ${
                          message.type === 'user' 
                            ? 'bg-gradient-to-r from-blue-50 to-blue-100 border-l-4 border-blue-500 ml-8' 
                            : message.type === 'ai' 
                            ? 'bg-gradient-to-r from-green-50 to-green-100 border-l-4 border-green-500 mr-8' 
                            : 'bg-gradient-to-r from-red-50 to-red-100 border-l-4 border-red-500'
                        }`}>
                          <div className="flex justify-between items-center mb-2">
                            <span className="font-semibold text-sm">
                              {message.type === 'user' ? '👤 You' : 
                               message.type === 'ai' ? '🤖 HealthPulse AI' : 
                               '⚠️ System'}
                            </span>
                            <span className="text-xs text-gray-500">{message.timestamp}</span>
                          </div>
                          <div className="text-sm leading-relaxed whitespace-pre-wrap">
                            {message.content
                              .replace(/\*\*(.*?)\*\*/g, '$1')  // Remove **bold** formatting
                              .replace(/\*(.*?)\*/g, '$1')      // Remove *italic* formatting  
                              .replace(/#{1,6}\s*/g, '')        // Remove markdown headers
                              .replace(/`(.*?)`/g, '$1')        // Remove code backticks
                              .replace(/\[(.*?)\]\(.*?\)/g, '$1') // Remove markdown links, keep text
                            }
                          </div>
                        </div>
                      ))}
                      {loading && (
                        <div className="bg-gradient-to-r from-orange-50 to-orange-100 border-l-4 border-orange-500 mr-8 p-4 rounded-2xl">
                          <div className="flex justify-between items-center mb-2">
                            <span className="font-semibold text-sm">🤖 HealthPulse AI</span>
                          </div>
                          <div className="flex items-center gap-2 text-sm">
                            <div className="flex gap-1">
                              <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce"></div>
                              <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
                              <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
                            </div>
                            Analyzing your request...
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                </div>
                
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={currentMessage}
                    onChange={(e) => setCurrentMessage(e.target.value)}
                    placeholder="Ask about doctors, equipment, staffing recommendations..."
                    className="flex-1 px-4 py-3 border-2 border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-4 focus:ring-blue-500/10 transition-all duration-300"
                    onKeyPress={(e) => handleKeyPress(e, sendMessage)}
                    disabled={loading}
                  />
                  <button 
                    onClick={sendMessage}
                    disabled={loading || !currentMessage.trim()}
                    className="px-4 py-3 bg-gradient-to-r from-blue-500 to-purple-600 text-white font-semibold rounded-xl hover:shadow-lg hover:shadow-blue-500/25 transform hover:-translate-y-0.5 transition-all duration-300 disabled:opacity-60 disabled:cursor-not-allowed disabled:transform-none min-w-[60px] flex items-center justify-center"
                  >
                    {loading ? '⏳' : '➤'}
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  )
}

export default Dashboard