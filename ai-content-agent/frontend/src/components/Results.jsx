import { useState } from 'react'
import ContentCard from './ContentCard'

export default function Results({ results }) {
  const [selectedTab, setSelectedTab] = useState('all')

  const filteredResults = selectedTab === 'all' ? results : results

  if (results.length === 0) {
    return (
      <section>
        <div className="bg-white rounded-2xl shadow-xl p-12 text-center border border-gray-100">
          <div className="text-6xl mb-4">📝</div>
          <h3 className="text-xl font-bold text-gray-800 mb-2">还没有内容</h3>
          <p className="text-gray-500">在上方设置参数并开始生成内容</p>
        </div>
      </section>
    )
  }

  return (
    <section>
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold text-gray-800 flex items-center gap-2">
          <span>📦</span> 生成结果 ({results.length} 条)
        </h2>
      </div>
      <div className="grid gap-6 md:grid-cols-1 lg:grid-cols-2">
        {filteredResults.map((item, index) => (
          <ContentCard key={index} item={item} index={index} />
        ))}
      </div>
    </section>
  )
}
