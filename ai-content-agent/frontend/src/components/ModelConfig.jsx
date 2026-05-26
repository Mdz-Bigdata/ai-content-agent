import { useState, useEffect } from 'react'

// 模型类型配置
const MODEL_TYPE_CONFIG = {
  text: {
    label: '文本模型',
    description: '用于生成短视频文案等文本内容',
    icon: '📝',
    supportedProviders: ['deepseek', 'openai', 'anthropic', 'volcengine', 'gemini', 'dashscope']
  },
  image: {
    label: '图像模型',
    description: '用于生成视频封面等图像内容',
    icon: '🖼️',
    supportedProviders: ['openai', 'volcengine', 'gemini', 'dashscope']
  },
  video: {
    label: '视频模型',
    description: '用于生成短视频内容',
    icon: '🎬',
    supportedProviders: ['openai', 'volcengine', 'gemini', 'dashscope', 'kling']
  }
}

function ModelConfigSection({ modelType, providers, savedModels, onRefresh }) {
  const [selectedProvider, setSelectedProvider] = useState(null)
  const [apiKey, setApiKey] = useState('')
  const [baseUrl, setBaseUrl] = useState('')
  const [fetchedModels, setFetchedModels] = useState([])
  const [selectedModels, setSelectedModels] = useState([])
  const [loading, setLoading] = useState(false)
  const [testing, setTesting] = useState(false)
  const [fetching, setFetching] = useState(false)
  const [testResult, setTestResult] = useState(null)
  const [message, setMessage] = useState('')
  const [messageType, setMessageType] = useState('')

  const config = MODEL_TYPE_CONFIG[modelType]
  
  // 过滤支持的供应商
  const filteredProviders = providers.filter(p => 
    config.supportedProviders.includes(p.name)
  )
  
  // 过滤对应类型的已保存模型
  const filteredModels = savedModels.filter(m => m.model_type === modelType)

  // 当选择供应商时，自动填充base_url
  useEffect(() => {
    if (selectedProvider) {
      setBaseUrl(selectedProvider.base_url)
      setApiKey(selectedProvider.api_key || '')
    }
  }, [selectedProvider])

  const showMessage = (text, type) => {
    setMessage(text)
    setMessageType(type)
    setTimeout(() => {
      setMessage('')
      setMessageType('')
    }, 3000)
  }

  const handleProviderChange = (e) => {
    const providerId = parseInt(e.target.value)
    const provider = filteredProviders.find(p => p.id === providerId)
    setSelectedProvider(provider)
    setFetchedModels([])
    setSelectedModels([])
    setTestResult(null)
  }

  const handleFetchModels = async () => {
    if (!selectedProvider || !apiKey) {
      showMessage('请先选择供应商并填写API Key', 'error')
      return
    }

    setFetching(true)
    try {
      const response = await fetch('/api/models/fetch', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          api_key: apiKey,
          base_url: baseUrl,
          provider_name: selectedProvider.name
        })
      })
      const data = await response.json()
      if (data.success) {
        setFetchedModels(data.models)
        showMessage(`成功获取 ${data.models.length} 个模型`, 'success')
      }
    } catch (error) {
      console.error('Failed to fetch models:', error)
      showMessage('获取模型列表失败', 'error')
    } finally {
      setFetching(false)
    }
  }

  const handleTestConnection = async () => {
    if (!selectedProvider || !apiKey) {
      showMessage('请先选择供应商并填写API Key', 'error')
      return
    }

    setTesting(true)
    try {
      const response = await fetch('/api/models/test-connection', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          api_key: apiKey,
          base_url: baseUrl,
          provider_name: selectedProvider.name
        })
      })
      const data = await response.json()
      setTestResult(data.connected)
      if (data.connected) {
        showMessage('连接成功！', 'success')
      } else {
        showMessage('连接失败，请检查API Key和Base URL', 'error')
      }
    } catch (error) {
      console.error('Failed to test connection:', error)
      setTestResult(false)
      showMessage('连接测试失败', 'error')
    } finally {
      setTesting(false)
    }
  }

  const handleModelSelect = (modelId) => {
    setSelectedModels(prev => {
      if (prev.includes(modelId)) {
        return prev.filter(id => id !== modelId)
      } else {
        return [...prev, modelId]
      }
    })
  }

  const handleSaveConfig = async () => {
    if (!selectedProvider || !apiKey) {
      showMessage('请先选择供应商并填写API Key', 'error')
      return
    }

    setLoading(true)
    try {
      // 1. 保存API Key和Base URL
      await fetch(`/api/providers/${selectedProvider.id}/config`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          api_key: apiKey,
          base_url: baseUrl 
        })
      })

      // 2. 保存选中的模型
      for (const modelId of selectedModels) {
        const model = fetchedModels.find(m => m.id === modelId)
        if (model) {
          await fetch('/api/models', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              provider_id: selectedProvider.id,
              model_name: model.model_name,
              model_type: modelType
            })
          })
        }
      }

      await onRefresh()
      showMessage('配置保存成功！', 'success')
    } catch (error) {
      console.error('Failed to save config:', error)
      showMessage('保存配置失败', 'error')
    } finally {
      setLoading(false)
    }
  }

  const handleSetDefault = async (modelId) => {
    try {
      await fetch('/api/models/default', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ model_id: modelId })
      })
      await onRefresh()
      showMessage('已设置为默认模型', 'success')
    } catch (error) {
      console.error('Failed to set default model:', error)
      showMessage('设置失败', 'error')
    }
  }

  const handleDeleteModel = async (modelId) => {
    if (!confirm('确定要删除这个模型吗？')) return
    
    try {
      await fetch(`/api/models/${modelId}`, {
        method: 'DELETE'
      })
      await onRefresh()
      showMessage('模型已删除', 'success')
    } catch (error) {
      console.error('Failed to delete model:', error)
      showMessage('删除失败', 'error')
    }
  }

  return (
    <div className="bg-white rounded-xl shadow-md p-6">
      <div className="flex items-center gap-3 mb-4">
        <span className="text-2xl">{config.icon}</span>
        <div>
          <h3 className="text-lg font-semibold text-gray-800">{config.label}</h3>
          <p className="text-sm text-gray-500">{config.description}</p>
        </div>
      </div>

      {/* 消息提示 */}
      {message && (
        <div className={`mb-4 p-3 rounded-lg ${
          messageType === 'success' ? 'bg-green-100 text-green-700' : 
          'bg-red-100 text-red-700'
        }`}>
          {message}
        </div>
      )}

      {/* 供应商选择 */}
      <div className="mb-4">
        <label className="block text-sm font-medium text-gray-700 mb-2">
          选择模型供应商
        </label>
        <select
          value={selectedProvider?.id || ''}
          onChange={handleProviderChange}
          className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
        >
          <option value="">请选择供应商</option>
          {filteredProviders.map(provider => (
            <option key={provider.id} value={provider.id}>
              {provider.display_name}
            </option>
          ))}
        </select>
      </div>

      {selectedProvider && (
        <>
          {/* Base URL */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Base URL
            </label>
            <input
              type="text"
              value={baseUrl}
              onChange={(e) => setBaseUrl(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              placeholder="https://api.example.com/v1"
            />
          </div>

          {/* API Key */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              API Key
            </label>
            <input
              type="password"
              value={apiKey}
              onChange={(e) => setApiKey(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              placeholder="请输入API Key"
            />
          </div>

          {/* 连接测试和获取模型 */}
          <div className="flex gap-3 mb-4">
            <button
              onClick={handleTestConnection}
              disabled={testing || !apiKey}
              className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {testing ? '测试中...' : '测试连接'}
            </button>
            <button
              onClick={handleFetchModels}
              disabled={fetching || !apiKey}
              className="flex-1 px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {fetching ? '获取中...' : '获取模型列表'}
            </button>
          </div>

          {/* 测试结果 */}
          {testResult !== null && (
            <div className={`mb-4 p-3 rounded-lg ${
              testResult ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'
            }`}>
              {testResult ? '✓ 连接成功！' : '✗ 连接失败'}
            </div>
          )}

          {/* 模型列表选择 */}
          {fetchedModels.length > 0 && (
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                选择要保存的模型 ({selectedModels.length} 个已选)
              </label>
              <div className="max-h-40 overflow-y-auto border border-gray-200 rounded-lg p-3">
                {fetchedModels.map(model => (
                  <label key={model.id} className="flex items-center mb-2 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={selectedModels.includes(model.id)}
                      onChange={() => handleModelSelect(model.id)}
                      className="mr-2 h-4 w-4 text-blue-600 rounded"
                    />
                    <span className="text-sm text-gray-700">{model.model_name}</span>
                  </label>
                ))}
              </div>
            </div>
          )}

          {/* 保存按钮 */}
          <button
            onClick={handleSaveConfig}
            disabled={loading || !apiKey}
            className="w-full px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            {loading ? '保存中...' : '保存配置'}
          </button>
        </>
      )}

      {/* 已保存的模型列表 */}
      {filteredModels.length > 0 && (
        <div className="mt-6 pt-6 border-t border-gray-200">
          <h4 className="text-sm font-semibold text-gray-700 mb-3">
            已保存的模型 ({filteredModels.length})
          </h4>
          <div className="space-y-2 max-h-48 overflow-y-auto">
            {filteredModels.map(model => {
              const provider = providers.find(p => p.id === model.provider_id)
              return (
                <div key={model.id} className="border border-gray-200 rounded-lg p-3">
                  <div className="flex justify-between items-start">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="font-medium text-gray-800 text-sm">{model.model_name}</span>
                        {model.is_default && (
                          <span className="px-2 py-0.5 bg-yellow-100 text-yellow-700 text-xs rounded-full">
                            默认
                          </span>
                        )}
                      </div>
                      <p className="text-xs text-gray-500 mt-1">
                        {provider?.display_name}
                      </p>
                    </div>
                    <div className="flex gap-2">
                      {!model.is_default && (
                        <button
                          onClick={() => handleSetDefault(model.id)}
                          className="px-2 py-1 text-xs bg-blue-100 text-blue-700 rounded hover:bg-blue-200 transition-colors"
                        >
                          设为默认
                        </button>
                      )}
                      <button
                        onClick={() => handleDeleteModel(model.id)}
                        className="px-2 py-1 text-xs bg-red-100 text-red-700 rounded hover:bg-red-200 transition-colors"
                      >
                        删除
                      </button>
                    </div>
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}

export default function ModelConfig() {
  const [providers, setProviders] = useState([])
  const [savedModels, setSavedModels] = useState([])

  // 初始化时获取供应商列表和模型列表
  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    try {
      const [providersRes, modelsRes] = await Promise.all([
        fetch('/api/providers'),
        fetch('/api/models')
      ])
      
      const providersData = await providersRes.json()
      const modelsData = await modelsRes.json()
      
      if (providersData.success) {
        setProviders(providersData.providers)
      }
      if (modelsData.success) {
        setSavedModels(modelsData.models)
      }
    } catch (error) {
      console.error('Failed to fetch data:', error)
    }
  }

  return (
    <div className="max-w-7xl mx-auto">
      <h2 className="text-2xl font-bold text-gray-800 mb-6">模型配置管理</h2>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* 文本模型配置 */}
        <ModelConfigSection
          key="text"
          modelType="text"
          providers={providers}
          savedModels={savedModels}
          onRefresh={fetchData}
        />

        {/* 图像模型配置 */}
        <ModelConfigSection
          key="image"
          modelType="image"
          providers={providers}
          savedModels={savedModels}
          onRefresh={fetchData}
        />

        {/* 视频模型配置 */}
        <ModelConfigSection
          key="video"
          modelType="video"
          providers={providers}
          savedModels={savedModels}
          onRefresh={fetchData}
        />
      </div>
    </div>
  )
}
