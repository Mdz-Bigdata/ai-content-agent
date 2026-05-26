import { useState } from 'react'

export default function ContentCard({ item, index }) {
  const [activeTab, setActiveTab] = useState('script')

  // 兼容新旧数据格式
  const getImageUrl = () => {
    if (item.image_url) {
      return item.image_url
    }
    if (item.image) {
      const parts = item.image.split(/[/\\]/)
      const filename = parts[parts.length - 1]
      return `/api/images/${filename}`
    }
    return `/api/images/cover_${String(index + 1).padStart(3, '0')}.png`
  }

  const getVideoUrl = () => {
    if (item.video_url) {
      return item.video_url
    }
    if (item.video) {
      const parts = item.video.split(/[/\\]/)
      const filename = parts[parts.length - 1]
      return `/api/videos/${filename}`
    }
    return `/api/videos/video_${String(index + 1).padStart(3, '0')}.mp4`
  }

  const getImageFilenameFromUrl = (url) => {
    const parts = url.split('/')
    return parts[parts.length - 1]
  }

  const hasImage = !!(item.image || item.image_url)
  const hasVideo = !!(item.video || item.video_url)

  // 获取生成方式的显示名称
  const getModeLabel = (mode) => {
    const modeMap = {
      'text_only': '纯文本',
      'image_script': '文案+图片',
      'image_material': '素材+图片'
    }
    return modeMap[mode] || '普通'
  }

  const getModeColor = (mode) => {
    const colorMap = {
      'text_only': 'from-blue-500 to-cyan-500',
      'image_script': 'from-purple-500 to-pink-500',
      'image_material': 'from-orange-500 to-red-500'
    }
    return colorMap[mode] || 'from-blue-500 to-purple-500'
  }

  return (
    <div className="bg-white rounded-2xl shadow-lg overflow-hidden border border-gray-100 hover:shadow-xl transition-shadow">
      <div className={`bg-gradient-to-r ${getModeColor(item.mode)} px-6 py-4`}>
        <div className="flex items-center gap-3">
          <span className="bg-white/20 text-white px-3 py-1 rounded-full text-sm font-bold">
            #{index + 1}
          </span>
          {item.mode && (
            <span className="bg-white/20 text-white px-3 py-1 rounded-full text-xs font-medium">
              {getModeLabel(item.mode)}
            </span>
          )}
          <h3 className="text-white font-bold line-clamp-1 flex-1">{item.topic}</h3>
        </div>
      </div>

      <div className="p-6">
        <div className="flex gap-2 mb-4">
          <button
            onClick={() => setActiveTab('script')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              activeTab === 'script'
                ? 'bg-blue-100 text-blue-700'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            📝 文案
          </button>
          {hasImage && (
            <button
              onClick={() => setActiveTab('image')}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                activeTab === 'image'
                  ? 'bg-blue-100 text-blue-700'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              🖼️ 图片 ✅
            </button>
          )}
          {hasVideo && (
            <button
              onClick={() => setActiveTab('video')}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                activeTab === 'video'
                  ? 'bg-blue-100 text-blue-700'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              🎬 视频 ✅
            </button>
          )}
        </div>

        <div className="min-h-[200px]">
          {activeTab === 'script' && (
            <div className="bg-gray-50 rounded-xl p-4">
              <pre className="whitespace-pre-wrap text-sm text-gray-700">
                {item.script}
              </pre>
            </div>
          )}

          {activeTab === 'image' && hasImage && (
            <div className="bg-gray-100 rounded-xl overflow-hidden">
              <div>
                <img
                  src={getImageUrl()}
                  alt={item.topic}
                  className="w-full h-auto"
                />
                <div className="p-4 text-center">
                  <a
                    href={getImageUrl()}
                    download={getImageFilenameFromUrl(getImageUrl())}
                    className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm"
                  >
                    📥 下载图片
                  </a>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'video' && hasVideo && (
            <div className="bg-gray-100 rounded-xl overflow-hidden">
              <div>
                <video
                  src={getVideoUrl()}
                  controls
                  className="w-full"
                />
                <div className="p-4 text-center">
                  <a
                    href={getVideoUrl()}
                    download={getImageFilenameFromUrl(getVideoUrl())}
                    className="inline-flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm"
                  >
                    📥 下载视频
                  </a>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
