export default function Header() {
  return (
    <header className="bg-gradient-to-r from-blue-600 to-purple-600 text-white shadow-lg">
      <div className="container mx-auto px-4 py-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold flex items-center gap-3">
              <span className="text-4xl">🤖</span>
              AI Content Agent
            </h1>
            <p className="mt-2 text-blue-100">智能短视频内容生成器</p>
          </div>
          <div className="flex gap-4">
            <div className="text-right">
              <p className="text-sm text-blue-200">自动完成</p>
              <p className="font-semibold">选题 → 文案 → 封面 → 视频</p>
            </div>
          </div>
        </div>
      </div>
    </header>
  )
}
