import { useState, useEffect } from 'react'
import Header from './components/Header'
import Generator from './components/Generator'
import ECommerceGenerator from './components/ECommerceGenerator'
import Results from './components/Results'
import Footer from './components/Footer'
import ModelConfig from './components/ModelConfig'

function App() {
  const [results, setResults] = useState([])
  const [isGenerating, setIsGenerating] = useState(false)
  const [activeTab, setActiveTab] = useState('generator')
  const [generatorMode, setGeneratorMode] = useState('ecommerce') // 'normal' or 'ecommerce'

  const fetchResults = async () => {
    try {
      const response = await fetch('/api/results')
      const data = await response.json()
      if (data.success) {
        setResults(data.results)
      }
    } catch (error) {
      console.error('Failed to fetch results:', error)
    }
  }

  const handleGenerate = async (goal, count) => {
    setIsGenerating(true)
    try {
      const response = await fetch('/api/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ goal, count }),
      })
      const data = await response.json()
      if (data.success) {
        setResults(data.results)
      }
    } catch (error) {
      console.error('Failed to generate content:', error)
    } finally {
      setIsGenerating(false)
    }
  }

  const handleECommerceGenerate = async (requestData) => {
    setIsGenerating(true)
    try {
      const response = await fetch('/api/ecommerce/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestData),
      })
      const data = await response.json()
      if (data.success) {
        setResults(data.results)
      }
    } catch (error) {
      console.error('Failed to generate ecommerce video:', error)
    } finally {
      setIsGenerating(false)
    }
  }

  useEffect(() => {
    fetchResults()
  }, [])

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-blue-50">
      <Header />
      <main className="container mx-auto px-4 py-8">
        {/* 导航标签 */}
        <div className="flex gap-4 mb-6">
          <button
            onClick={() => setActiveTab('generator')}
            className={`px-4 py-2 rounded-lg font-medium transition-colors ${
              activeTab === 'generator'
                ? 'bg-blue-600 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
            }`}
          >
            内容生成
          </button>
          <button
            onClick={() => setActiveTab('config')}
            className={`px-4 py-2 rounded-lg font-medium transition-colors ${
              activeTab === 'config'
                ? 'bg-blue-600 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
            }`}
          >
            模型配置
          </button>
        </div>

        {activeTab === 'generator' ? (
          <>
            {/* 生成器模式选择 */}
            <div className="mb-6 flex gap-3">
              <button
                onClick={() => setGeneratorMode('normal')}
                className={`px-6 py-2 rounded-lg font-medium transition-all ${
                  generatorMode === 'normal'
                    ? 'bg-purple-600 text-white shadow-md'
                    : 'bg-white text-gray-700 hover:bg-gray-50 border border-gray-200'
                }`}
              >
                📝 普通内容生成
              </button>
              <button
                onClick={() => setGeneratorMode('ecommerce')}
                className={`px-6 py-2 rounded-lg font-medium transition-all ${
                  generatorMode === 'ecommerce'
                    ? 'bg-purple-600 text-white shadow-md'
                    : 'bg-white text-gray-700 hover:bg-gray-50 border border-gray-200'
                }`}
              >
                🛍️ 带货视频生成
              </button>
            </div>

            {generatorMode === 'normal' ? (
              <Generator onGenerate={handleGenerate} isGenerating={isGenerating} />
            ) : (
              <ECommerceGenerator onGenerate={handleECommerceGenerate} isGenerating={isGenerating} />
            )}
            <Results results={results} />
          </>
        ) : (
          <ModelConfig />
        )}
      </main>
      <Footer />
    </div>
  )
}

export default App
