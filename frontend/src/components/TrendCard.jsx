import { ExternalLink, TrendingUp, Hash, Award } from 'lucide-react'

export default function TrendCard({ trend, rank }) {
  const sourceColors = {
    google_trends: 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200',
    twitter: 'bg-sky-100 text-sky-800 dark:bg-sky-900 dark:text-sky-200',
    reddit: 'bg-orange-100 text-orange-800 dark:bg-orange-900 dark:text-orange-200',
    instagram: 'bg-pink-100 text-pink-800 dark:bg-pink-900 dark:text-pink-200',
    tiktok: 'bg-purple-100 text-purple-800 dark:bg-purple-900 dark:text-purple-200',
    amazon: 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200',
  }

  const sourceLabels = {
    google_trends: 'Google Trends',
    twitter: 'Twitter',
    reddit: 'Reddit',
    instagram: 'Instagram',
    tiktok: 'TikTok',
    amazon: 'Amazon',
  }

  const sourceColor = sourceColors[trend.source] || 'bg-gray-100 text-gray-800'
  const sourceLabel = sourceLabels[trend.source] || trend.source

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6 hover:shadow-lg transition-shadow">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <div className="flex items-center space-x-2 mb-2">
            <span className={`px-2 py-1 rounded text-xs font-medium ${sourceColor}`}>
              {sourceLabel}
            </span>
            {rank && (
              <span className={`flex items-center gap-1 px-2 py-1 rounded text-xs font-bold ${
                rank <= 3 ? 'bg-gradient-to-r from-yellow-400 to-yellow-600 text-white' :
                rank <= 10 ? 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200' :
                'bg-gray-100 text-gray-600 dark:bg-gray-700 dark:text-gray-300'
              }`}>
                <Award className="h-3 w-3" />
                #{rank}
              </span>
            )}
            {trend.industry && (
              <span className="px-2 py-1 rounded text-xs font-medium bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-200">
                {trend.industry}
              </span>
            )}
            {trend.is_spike && (
              <span className="px-2 py-1 rounded text-xs font-medium bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200 flex items-center">
                <TrendingUp className="h-3 w-3 mr-1" />
                Spike
              </span>
            )}
          </div>
          
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
            {trend.keyword}
          </h3>

          <div className="flex flex-wrap gap-4 text-sm text-gray-600 dark:text-gray-400">
            {trend.volume !== null && trend.volume !== undefined && trend.volume > 0 && (
              <div className="flex items-center">
                <Hash className="h-4 w-4 mr-1" />
                <span>
                  {trend.metadata?.rank 
                    ? `${trend.volume.toLocaleString()} popularity` 
                    : `Score: ${trend.volume}/100`
                  }
                </span>
              </div>
            )}
            
            {trend.metadata?.rank && (
              <div className="flex items-center text-purple-600 dark:text-purple-400">
                <span className="font-medium">Best Seller #{trend.metadata.rank}</span>
              </div>
            )}
            
            {trend.country && (
              <div>
                <span className="font-medium">{trend.country}</span>
              </div>
            )}

            {trend.growth_rate && trend.growth_rate !== 0 && (
              <div className={`flex items-center ${trend.growth_rate > 0 ? 'text-green-600 dark:text-green-400' : 'text-red-600 dark:text-red-400'}`}>
                <TrendingUp className="h-4 w-4 mr-1" />
                <span>{trend.growth_rate > 0 ? '+' : ''}{(trend.growth_rate * 100).toFixed(1)}%</span>
              </div>
            )}
            
            {trend.metadata?.price && (
              <div className="flex items-center text-green-600 dark:text-green-400">
                <span>€{trend.metadata.price.toFixed(2)}</span>
              </div>
            )}
          </div>

          {trend.metadata?.url && (
            <a
              href={trend.metadata.url}
              target="_blank"
              rel="noopener noreferrer"
              className="mt-3 inline-flex items-center text-sm text-primary-600 hover:text-primary-700 dark:text-primary-400 hover:underline"
            >
              View on {trend.source.replace('_', ' ')}
              <ExternalLink className="h-4 w-4 ml-1" />
            </a>
          )}
        </div>
      </div>
    </div>
  )
}

