import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { trendsApi } from '../services/api'
import TrendCard from '../components/TrendCard'
import Loading from '../components/Loading'
import ErrorMessage from '../components/ErrorMessage'
import { Calendar, ChevronDown } from 'lucide-react'

export default function History() {
  const [days, setDays] = useState(7)
  const [selectedSource, setSelectedSource] = useState('')

  const { data, isLoading, error } = useQuery({
    queryKey: ['trends', 'history', days, selectedSource],
    queryFn: () => trendsApi.getHistory(days, selectedSource || null),
  })

  const { data: sources } = useQuery({
    queryKey: ['sources'],
    queryFn: trendsApi.getSources,
  })

  if (error) {
    return <ErrorMessage message={`Failed to load history: ${error.message}`} />
  }

  return (
    <div>
      {/* Header */}
      <div className="mb-6">
        <h2 className="text-3xl font-bold text-gray-900 dark:text-white">
          Trend History
        </h2>
        <p className="mt-2 text-gray-600 dark:text-gray-400">
          Browse historical trends from the past {days} days
        </p>
      </div>

      {/* Filters */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-4 mb-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Time Period
            </label>
            <select
              value={days}
              onChange={(e) => setDays(Number(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent"
            >
              <option value={7}>Last 7 days</option>
              <option value={14}>Last 14 days</option>
              <option value={30}>Last 30 days</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Source
            </label>
            <select
              value={selectedSource}
              onChange={(e) => setSelectedSource(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent"
            >
              <option value="">All Sources</option>
              {sources?.sources?.map((source) => (
                <option key={source.id} value={source.id}>
                  {source.name}
                </option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Timeline */}
      {isLoading ? (
        <Loading />
      ) : data?.trends_by_date ? (
        <div className="space-y-8">
          {data.dates.map((date) => (
            <div key={date}>
              <div className="flex items-center mb-4">
                <Calendar className="h-5 w-5 text-primary-600 dark:text-primary-400 mr-2" />
                <h3 className="text-xl font-semibold text-gray-900 dark:text-white">
                  {date}
                </h3>
                <span className="ml-3 px-3 py-1 bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-200 rounded-full text-sm font-medium">
                  {data.trends_by_date[date].length} trends
                </span>
              </div>
              
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {data.trends_by_date[date].slice(0, 6).map((trend, index) => (
                  <TrendCard key={`${date}-${index}`} trend={trend} />
                ))}
              </div>
              
              {data.trends_by_date[date].length > 6 && (
                <button className="mt-4 w-full py-2 text-primary-600 dark:text-primary-400 hover:bg-gray-50 dark:hover:bg-gray-800 rounded-lg transition-colors flex items-center justify-center">
                  <ChevronDown className="h-5 w-5 mr-1" />
                  Show {data.trends_by_date[date].length - 6} more
                </button>
              )}
            </div>
          ))}
        </div>
      ) : (
        <div className="text-center py-12">
          <p className="text-gray-500 dark:text-gray-400">No historical data available</p>
        </div>
      )}
    </div>
  )
}

