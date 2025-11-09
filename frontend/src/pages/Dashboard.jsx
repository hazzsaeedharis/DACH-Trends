import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { trendsApi } from '../services/api'
import TrendCard from '../components/TrendCard'
import Loading from '../components/Loading'
import ErrorMessage from '../components/ErrorMessage'
import { Filter, RefreshCw } from 'lucide-react'

export default function Dashboard() {
  const [selectedSource, setSelectedSource] = useState('')
  const [selectedIndustry, setSelectedIndustry] = useState('')

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ['trends', 'latest', selectedSource, selectedIndustry],
    queryFn: () => trendsApi.getLatest({
      limit: 50,
      source: selectedSource || undefined,
      industry: selectedIndustry || undefined
    }),
    refetchInterval: 60000, // Refresh every 60 seconds
  })

  const { data: sources } = useQuery({
    queryKey: ['sources'],
    queryFn: trendsApi.getSources,
  })

  const { data: industries } = useQuery({
    queryKey: ['industries'],
    queryFn: trendsApi.getIndustries,
  })

  if (error) {
    return <ErrorMessage message={`Failed to load trends: ${error.message}`} />
  }

  return (
    <div>
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-3xl font-bold text-gray-900 dark:text-white">
              Latest Trends
            </h2>
            <p className="mt-2 text-gray-600 dark:text-gray-400">
              Real-time trending topics in the DACH region
            </p>
          </div>
          <button
            onClick={() => refetch()}
            className="flex items-center px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
          >
            <RefreshCw className="h-4 w-4 mr-2" />
            Refresh
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-4 mb-6">
        <div className="flex items-center space-x-4">
          <Filter className="h-5 w-5 text-gray-400" />
          
          <div className="flex-1 grid grid-cols-1 md:grid-cols-2 gap-4">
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

            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Industry
              </label>
              <select
                value={selectedIndustry}
                onChange={(e) => setSelectedIndustry(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg bg-white dark:bg-gray-700 text-gray-900 dark:text-white focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              >
                <option value="">All Industries</option>
                {industries?.industries?.map((industry) => (
                  <option key={industry} value={industry}>
                    {industry}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>
      </div>

      {/* Stats */}
      {data && (
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-4 mb-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-center">
            <div>
              <p className="text-2xl font-bold text-primary-600 dark:text-primary-400">
                {data.count}
              </p>
              <p className="text-sm text-gray-600 dark:text-gray-400">Total Trends</p>
            </div>
            <div>
              <p className="text-2xl font-bold text-primary-600 dark:text-primary-400">
                {data.date}
              </p>
              <p className="text-sm text-gray-600 dark:text-gray-400">Collection Date</p>
            </div>
            <div>
              <p className="text-2xl font-bold text-primary-600 dark:text-primary-400">
                {sources?.sources?.filter(s => s.enabled).length || 0}
              </p>
              <p className="text-sm text-gray-600 dark:text-gray-400">Active Sources</p>
            </div>
          </div>
        </div>
      )}

      {/* Trends Grid */}
      {isLoading ? (
        <Loading />
      ) : data?.trends?.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {data.trends.map((trend, index) => (
            <TrendCard key={`${trend.source}-${trend.keyword}-${index}`} trend={trend} rank={index + 1} />
          ))}
        </div>
      ) : (
        <div className="text-center py-12">
          <p className="text-gray-500 dark:text-gray-400">No trends found</p>
        </div>
      )}
    </div>
  )
}

