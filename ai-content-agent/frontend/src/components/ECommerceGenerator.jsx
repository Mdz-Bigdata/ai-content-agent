import { useState } from 'react'

export default function ECommerceGenerator({ onGenerate, isGenerating }) {
  const [mode, setMode] = useState('text_only')  // text_only, image_script, image_material
  const [goal, setGoal] = useState('生成带货视频')
  const [script, setScript] = useState('')
  const [materials, setMaterials] = useState([''])
  const [uploadedImages, setUploadedImages] = useState([])
  const [uploading, setUploading] = useState(false)

  const handleImageUpload = async (e) => {
    const files = Array.from(e.target.files)
    if (files.length === 0) return

    setUploading(true)
    try {
      const newImages = []
      for (const file of files) {
        const formData = new FormData()
        formData.append('file', file)
        
        const response = await fetch('/api/upload/image', {
          method: 'POST',
          body: formData
        })
        
        if (response.ok) {
          const data = await response.json()
          newImages.push(data.url)
        }
      }
      setUploadedImages([...uploadedImages, ...newImages])
    } catch (error) {
      console.error('Upload failed:', error)
    } finally {
      setUploading(false)
    }
  }

  const removeImage = (index) => {
    setUploadedImages(uploadedImages.filter((_, i) => i !== index))
  }

  const handleMaterialChange = (index, value) => {
    const newMaterials = [...materials]
    newMaterials[index] = value
    setMaterials(newMaterials)
  }

  const addMaterial = () => {
    setMaterials([...materials, ''])
  }

  const removeMaterial = (index) => {
    if (materials.length > 1) {
      setMaterials(materials.filter((_, i) => i !== index))
    }
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    
    const requestData = {
      mode: mode,
      goal: goal,
      script: script,
      count: 1,
      uploaded_images: uploadedImages,
      materials: materials.filter(m => m.trim() !== '')
    }
    
    onGenerate(requestData)
  }

  return (
    <section className="mb-10">
      <div className="bg-white rounded-2xl shadow-xl p-8 border border-gray-100">
        <h2 className="text-2xl font-bold text-gray-800 mb-6 flex items-center gap-2">
          <span>🛍️</span> 带货视频生成
        </h2>

        {/* 生成方式选择 */}
        <div className="mb-6">
          <label className="block text-sm font-semibold text-gray-700 mb-3">选择生成方式</label>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <button
              onClick={() => setMode('text_only')}
              className={`p-4 rounded-xl border-2 transition-all ${mode === 'text_only' ? 'border-blue-500 bg-blue-50' : 'border-gray-200 hover:border-gray-300'}`}
            >
              <div className="text-3xl mb-2">✨</div>
              <div className="font-semibold text-gray-800">方式1：纯文本</div>
              <div className="text-xs text-gray-500 mt-1">只输入描述，AI自动生成文案+图片+视频</div>
            </button>
            <button
              onClick={() => setMode('image_script')}
              className={`p-4 rounded-xl border-2 transition-all ${mode === 'image_script' ? 'border-blue-500 bg-blue-50' : 'border-gray-200 hover:border-gray-300'}`}
            >
              <div className="text-3xl mb-2">✍️ + 🖼️</div>
              <div className="font-semibold text-gray-800">方式2：文案+图片</div>
              <div className="text-xs text-gray-500 mt-1">自己写文案，上传图片，AI生成视频</div>
            </button>
            <button
              onClick={() => setMode('image_material')}
              className={`p-4 rounded-xl border-2 transition-all ${mode === 'image_material' ? 'border-blue-500 bg-blue-50' : 'border-gray-200 hover:border-gray-300'}`}
            >
              <div className="text-3xl mb-2">📋 + 🖼️</div>
              <div className="font-semibold text-gray-800">方式3：素材+图片</div>
              <div className="text-xs text-gray-500 mt-1">提供素材和图片，AI生成文案和视频</div>
            </button>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* 通用内容目标 */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">视频主题/目标</label>
            <textarea
              value={goal}
              onChange={(e) => setGoal(e.target.value)}
              className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all resize-none"
              rows={3}
              placeholder="描述你要生成什么样的带货视频..."
            />
          </div>

          {/* 方式1: 纯文本 - 不需要额外输入 */}
          
          {/* 方式2: 文案脚本 */}
          {mode === 'image_script' && (
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">文案脚本</label>
              <textarea
                value={script}
                onChange={(e) => setScript(e.target.value)}
                className="w-full px-4 py-3 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all resize-none"
                rows={6}
                placeholder="输入你的视频文案脚本..."
              />
            </div>
          )}

          {/* 方式3: 素材列表 */}
          {mode === 'image_material' && (
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">素材列表</label>
              <div className="space-y-3">
                {materials.map((material, index) => (
                  <div key={index} className="flex gap-2">
                    <input
                      type="text"
                      value={material}
                      onChange={(e) => handleMaterialChange(index, e.target.value)}
                      className="flex-1 px-4 py-2 border border-gray-300 rounded-xl focus:ring-2 focus:ring-blue-500"
                      placeholder={`素材 ${index + 1}...`}
                    />
                    <button
                      type="button"
                      onClick={() => removeMaterial(index)}
                      className="px-3 py-2 text-red-500 hover:bg-red-50 rounded-xl transition-all"
                    >
                      ✕
                    </button>
                  </div>
                ))}
                <button
                  type="button"
                  onClick={addMaterial}
                  className="w-full py-2 text-blue-500 hover:bg-blue-50 rounded-xl transition-all border border-dashed border-blue-300"
                >
                  + 添加素材
                </button>
              </div>
            </div>
          )}

          {/* 图片上传（所有三种方式都支持） */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">
              上传图片（可选）
              {mode === 'text_only' && <span className="text-gray-500 text-xs ml-2">有图片AI会更好地生成相关内容</span>}
            </label>
            <div className="border-2 border-dashed border-gray-300 rounded-xl p-6 text-center hover:border-blue-400 transition-all cursor-pointer">
              <input
                type="file"
                accept="image/*"
                multiple
                onChange={handleImageUpload}
                className="hidden"
                id="image-upload"
              />
              <label htmlFor="image-upload" className="cursor-pointer">
                <div className="text-4xl mb-2">🖼️</div>
                <div className="text-gray-600">点击或拖拽上传图片</div>
                <div className="text-xs text-gray-400 mt-1">支持 JPG, PNG, GIF 格式</div>
              </label>
            </div>
            
            {/* 已上传图片预览 */}
            {uploadedImages.length > 0 && (
              <div className="mt-4 grid grid-cols-4 gap-3">
                {uploadedImages.map((url, index) => (
                  <div key={index} className="relative">
                    <img
                      src={url}
                      alt={`Uploaded ${index}`}
                      className="w-full h-24 object-cover rounded-lg"
                    />
                    <button
                      type="button"
                      onClick={() => removeImage(index)}
                      className="absolute -top-2 -right-2 bg-red-500 text-white rounded-full w-6 h-6 flex items-center justify-center text-sm hover:bg-red-600"
                    >
                      ✕
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          <button
            type="submit"
            disabled={isGenerating || uploading}
            className={`w-full py-4 px-6 rounded-xl font-bold text-white transition-all transform hover:scale-[1.02] ${
              isGenerating || uploading
                ? 'bg-gray-400 cursor-not-allowed'
                : 'bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 shadow-lg'
            }`}
          >
            {isGenerating ? (
              <span className="flex items-center justify-center gap-2">
                <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                  <circle
                    className="opacity-25"
                    cx="12"
                    cy="12"
                    r="10"
                    stroke="currentColor"
                    strokeWidth="4"
                    fill="none"
                  />
                  <path
                    className="opacity-75"
                    fill="currentColor"
                    d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                  />
                </svg>
                生成中...
              </span>
            ) : (
              <span className="flex items-center justify-center gap-2">
                <span>🎬</span> 生成带货视频
              </span>
            )}
          </button>
        </form>
      </div>
    </section>
  )
}
