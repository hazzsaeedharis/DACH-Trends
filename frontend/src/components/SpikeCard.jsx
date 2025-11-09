import { Zap, TrendingUp } from 'lucide-react'

export default function SpikeCard({ spike }) {
  const platforms = Array.isArray(spike.platforms) 
    ? spike.platforms 
    : (typeof spike.platforms === 'string' ? JSON.parse(spike.platforms) : [])

  const platformColors = {
    google_trends: 'bg-blue-500',
    twitter: 'bg-sky-500',
    reddit: 'bg-orange-500',
    instagram: 'bg-pink-500',
    tiktok: 'bg-purple-500',
    amazon: 'bg-yellow-500',
  }

  return (
    <div className="bg-gradient-to-br from-red-50 to-orange-50 dark:from-red-900/20 dark:to-orange-900/20 rounded-lg shadow-md p-6 border-2 border-red-200 dark:border-red-800">
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center space-x-2">
          <Zap className="h-6 w-6 text-red-600 dark:text-red-400" />
          <h3 className="text-xl font-bold text-gray-900 dark:text-white">
            {spike.keyword}
          </h3>
        </div>
        <div className="flex items-center space-x-2">
          <TrendingUp className="h-5 w-5 text-red-600 dark:text-red-400" />
          <span className="text-lg font-semibold text-red-600 dark:text-red-400">
            {spike.spike_score?.toFixed(1) || 'N/A'}
          </span>
        </div>
      </div>

      {spike.description && (
        <p className="text-gray-700 dark:text-gray-300 mb-4">
          {spike.description}
        </p>
      )}

      <div className="flex flex-wrap gap-2 mb-3">
        {platforms.map((platform) => (
          <span
            key={platform}
            className={`px-3 py-1 rounded-full text-xs font-medium text-white ${
              platformColors[platform] || 'bg-gray-500'
            }`}
          >
            {platform}
          </span>
        ))}
      </div>

      <div className="grid grid-cols-2 gap-4 text-sm">
        <div>
          <span className="text-gray-600 dark:text-gray-400">Platforms: </span>
          <span className="font-semibold text-gray-900 dark:text-white">
            {platforms.length}
          </span>
        </div>
        <div>
          <span className="text-gray-600 dark:text-gray-400">Detected: </span>
          <span className="font-semibold text-gray-900 dark:text-white">
            {spike.detected_at}
          </span>
        </div>
      </div>
    </div>
  )
}

