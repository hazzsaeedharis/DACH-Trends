import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { trendsApi } from '../services/api'
import SpikeCard from '../components/SpikeCard'
import Loading from '../components/Loading'
import ErrorMessage from '../components/ErrorMessage'
import { Zap } from 'lucide-react'

export default function Spikes() {
  const [days, setDays] = useState(7)

  const { data, isLoading, error } = useQuery({
    queryKey: ['spikes', days],
    queryFn: () => trendsApi.getSpikes(days),
  })

  if (error) {
    return <ErrorMessage message={`Failed to load spike events: ${error.message}`} />
  }

  return (
    <div>
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center">
          <Zap className="h-8 w-8 text-red-600 dark:text-red-400 mr-3" />
          <div>
            <h2 className="text-3xl font-bold text-gray-900 dark:text-white">
              Spike Events
            </h2>
            <p className="mt-2 text-gray-600 dark:text-gray-400">
              Viral trends appearing across multiple platforms
            </p>
          </div>
        </div>
      </div>

      {/* Filter */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-4 mb-6">
        <div className="max-w-md">
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Time Period
          </label>
          <select
            value={days}
            onChange={(e) => setDays(Number(e.target.value))}
            className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent"
          >
            <option value={1}>Today</option>
            <option value={7}>Last 7 days</option>
            <option value={14}>Last 14 days</option>
            <option value={30}>Last 30 days</option>
          </select>
        </div>
      </div>

      {/* Stats */}
      {data && (
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-4 mb-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-center">
            <div>
              <p className="text-3xl font-bold text-red-600 dark:text-red-400">
                {data.count}
              </p>
              <p className="text-sm text-gray-600 dark:text-gray-400">Spike Events Detected</p>
            </div>
            <div>
              <p className="text-3xl font-bold text-red-600 dark:text-red-400">
                {days}
              </p>
              <p className="text-sm text-gray-600 dark:text-gray-400">Days Analyzed</p>
            </div>
          </div>
        </div>
      )}

      {/* Spikes List */}
      {isLoading ? (
        <Loading />
      ) : data?.spikes?.length > 0 ? (
        <div className="space-y-6">
          {data.spikes.map((spike, index) => (
            <SpikeCard key={`${spike.keyword}-${index}`} spike={spike} />
          ))}
        </div>
      ) : (
        <div className="text-center py-12 bg-white dark:bg-gray-800 rounded-lg shadow">
          <Zap className="h-16 w-16 text-gray-300 dark:text-gray-600 mx-auto mb-4" />
          <p className="text-gray-500 dark:text-gray-400 text-lg">
            No spike events detected in the selected period
          </p>
          <p className="text-gray-400 dark:text-gray-500 text-sm mt-2">
            Spikes are detected when trends appear across multiple platforms simultaneously
          </p>
        </div>
      )}
    </div>
  )
}

