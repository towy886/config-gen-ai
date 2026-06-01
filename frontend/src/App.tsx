import { useState } from 'react'
import { Sparkles, FileText, CheckCircle, AlertCircle } from 'lucide-react'
import axios from 'axios'

const CONFIG_TYPES = [
  { id: 'docker-compose', name: 'Docker Compose', description: '多容器应用编排' },
  { id: 'kubernetes', name: 'Kubernetes', description: 'K8s资源定义' },
  { id: 'nginx', name: 'Nginx', description: 'Web服务器配置' },
  { id: 'apache', name: 'Apache', description: 'Web服务器配置' },
  { id: 'terraform', name: 'Terraform', description: '基础设施即代码' },
  { id: 'dockerfile', name: 'Dockerfile', description: '容器镜像构建' },
]

function App() {
  const [description, setDescription] = useState('')
  const [configType, setConfigType] = useState('docker-compose')
  const [language, setLanguage] = useState('zh')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<{ config: string; explanation: string } | null>(null)
  const [error, setError] = useState('')

  const handleGenerate = async () => {
    if (!description.trim()) {
      setError('请输入配置描述')
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await axios.post('http://localhost:8000/generate', {
        description,
        config_type: configType,
        language,
      })

      setResult({
        config: response.data.config,
        explanation: response.data.explanation,
      })
    } catch (err: any) {
      setError(err.response?.data?.detail || '生成配置失败，请检查后端服务是否运行')
    } finally {
      setLoading(false)
    }
  }

  const handleCopy = () => {
    if (result?.config) {
      navigator.clipboard.writeText(result.config)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-8 max-w-6xl">
        {/* Header */}
        <div className="text-center mb-12">
          <div className="flex items-center justify-center mb-4">
            <Sparkles className="w-12 h-12 text-indigo-600 mr-3" />
            <h1 className="text-4xl font-bold text-gray-800">ConfigGen AI</h1>
          </div>
          <p className="text-gray-600 text-lg">用自然语言生成配置文件</p>
        </div>

        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Input Section */}
          <div className="bg-white rounded-2xl shadow-lg p-6">
            <h2 className="text-xl font-semibold mb-4 flex items-center">
              <FileText className="w-5 h-5 mr-2 text-indigo-600" />
              配置生成
            </h2>

            {/* Config Type Selection */}
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                配置类型
              </label>
              <select
                value={configType}
                onChange={(e) => setConfigType(e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              >
                {CONFIG_TYPES.map((type) => (
                  <option key={type.id} value={type.id}>
                    {type.name} - {type.description}
                  </option>
                ))}
              </select>
            </div>

            {/* Language Selection */}
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                语言
              </label>
              <select
                value={language}
                onChange={(e) => setLanguage(e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
              >
                <option value="zh">中文</option>
                <option value="en">English</option>
              </select>
            </div>

            {/* Description Input */}
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                配置描述
              </label>
              <textarea
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="例如：一个包含nginx和redis的docker compose配置"
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent h-32 resize-none"
              />
            </div>

            {/* Error Message */}
            {error && (
              <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg flex items-start">
                <AlertCircle className="w-5 h-5 text-red-500 mr-2 flex-shrink-0 mt-0.5" />
                <span className="text-red-700 text-sm">{error}</span>
              </div>
            )}

            {/* Generate Button */}
            <button
              onClick={handleGenerate}
              disabled={loading}
              className="w-full bg-indigo-600 text-white py-3 px-6 rounded-lg font-medium hover:bg-indigo-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center"
            >
              {loading ? (
                <>
                  <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
                  生成中...
                </>
              ) : (
                <>
                  <Sparkles className="w-5 h-5 mr-2" />
                  生成配置
                </>
              )}
            </button>
          </div>

          {/* Output Section */}
          <div className="bg-white rounded-2xl shadow-lg p-6">
            <h2 className="text-xl font-semibold mb-4 flex items-center">
              <FileText className="w-5 h-5 mr-2 text-indigo-600" />
              生成结果
            </h2>

            {result ? (
              <div className="space-y-4">
                {/* Config Output */}
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label className="block text-sm font-medium text-gray-700">
                      配置文件
                    </label>
                    <button
                      onClick={handleCopy}
                      className="text-sm text-indigo-600 hover:text-indigo-800"
                    >
                      复制
                    </button>
                  </div>
                  <pre className="bg-gray-900 text-gray-100 p-4 rounded-lg overflow-x-auto text-sm">
                    <code>{result.config}</code>
                  </pre>
                </div>

                {/* Explanation */}
                {result.explanation && (
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      说明
                    </label>
                    <div className="bg-indigo-50 p-4 rounded-lg">
                      <p className="text-gray-700 text-sm">{result.explanation}</p>
                    </div>
                  </div>
                )}
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center h-64 text-gray-400">
                <FileText className="w-16 h-16 mb-4" />
                <p>生成的配置将显示在这里</p>
              </div>
            )}
          </div>
        </div>

        {/* Footer */}
        <div className="text-center mt-12 text-gray-500 text-sm">
          <p>Powered by OpenAI GPT-4 | ConfigGen AI v0.1.0</p>
        </div>
      </div>
    </div>
  )
}

export default App
