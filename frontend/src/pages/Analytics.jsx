import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { trendsApi } from '../services/api'
import Loading from '../components/Loading'
import ErrorMessage from '../components/ErrorMessage'
import SpikeCard from '../components/SpikeCard'
import { BarChart3, PieChart, TrendingUp } from 'lucide-react'
import { BarChart, Bar, PieChart as RePieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#06b6d4', '#84cc16']

export default function Analytics() {
  const [days, setDays] = useState(7)

  const { data, isLoading, error } = useQuery({
    queryKey: ['analytics', days],
    queryFn: () => trendsApi.getAnalytics(days),
  })

  if (error) {
    return <ErrorMessage message={`Failed to load analytics: ${error.message}`} />
  }

  // Prepare chart data
  const industryData = data?.by_industry 
    ? Object.entries(data.by_industry).map(([name, value]) => ({
        name,
        value,
      }))
    : []

  const sourceData = data?.by_source 
    ? Object.entries(data.by_source).map(([name, value]) => ({
        name: name.replace('_', ' '),
        trends: value,
      }))
    : []

  return (
    <div>
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center">
          <BarChart3 className="h-8 w-8 text-primary-600 dark:text-primary-400 mr-3" />
          <div>
            <h2 className="text-3xl font-bold text-gray-900 dark:text-white">
              Analytics & Insights
            </h2>
            <p className="mt-2 text-gray-600 dark:text-gray-400">
              Aggregated statistics and trends analysis
            </p>
          </div>
        </div>
      </div>

      {/* Filter */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-4 mb-6">
        <div className="max-w-md">
          <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
            Analysis Period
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
      </div>

      {isLoading ? (
        <Loading />
      ) : data ? (
        <div className="space-y-6">
          {/* Summary Stats */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">Total Trends</p>
                  <p className="text-3xl font-bold text-gray-900 dark:text-white mt-2">
                    {data.summary?.total_trends?.toLocaleString() || 0}
                  </p>
                </div>
                <TrendingUp className="h-12 w-12 text-primary-600 dark:text-primary-400 opacity-20" />
              </div>
            </div>

            <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">Unique Keywords</p>
                  <p className="text-3xl font-bold text-gray-900 dark:text-white mt-2">
                    {data.summary?.unique_keywords?.toLocaleString() || 0}
                  </p>
                </div>
                <BarChart3 className="h-12 w-12 text-green-600 dark:text-green-400 opacity-20" />
              </div>
            </div>

            <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">Spike Events</p>
                  <p className="text-3xl font-bold text-gray-900 dark:text-white mt-2">
                    {data.summary?.spike_events || 0}
                  </p>
                </div>
                <div className="h-12 w-12 bg-red-100 dark:bg-red-900 rounded-full flex items-center justify-center">
                  <span className="text-2xl">🔥</span>
                </div>
              </div>
            </div>

            <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">Top Industry</p>
                  <p className="text-lg font-bold text-gray-900 dark:text-white mt-2">
                    {data.summary?.top_industry || 'N/A'}
                  </p>
                </div>
                <PieChart className="h-12 w-12 text-purple-600 dark:text-purple-400 opacity-20" />
              </div>
            </div>
          </div>

          {/* Charts */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Industry Distribution */}
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                Trends by Industry
              </h3>
              {industryData.length > 0 ? (
                <ResponsiveContainer width="100%" height={300}>
                  <RePieChart>
                    <Pie
                      data={industryData}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                      outerRadius={80}
                      fill="#8884d8"
                      dataKey="value"
                    >
                      {industryData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </RePieChart>
                </ResponsiveContainer>
              ) : (
                <p className="text-gray-500 dark:text-gray-400 text-center py-12">No data available</p>
              )}
            </div>

            {/* Source Distribution */}
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                Trends by Source
              </h3>
              {sourceData.length > 0 ? (
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={sourceData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" angle={-45} textAnchor="end" height={100} />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="trends" fill="#3b82f6" />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <p className="text-gray-500 dark:text-gray-400 text-center py-12">No data available</p>
              )}
            </div>
          </div>

          {/* Recent Spikes */}
          {data.recent_spikes && data.recent_spikes.length > 0 && (
            <div>
              <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
                Recent Spike Events
              </h3>
              <div className="space-y-4">
                {data.recent_spikes.map((spike, index) => (
                  <SpikeCard key={`spike-${index}`} spike={spike} />
                ))}
              </div>
            </div>
          )}
        </div>
      ) : (
        <div className="text-center py-12">
          <p className="text-gray-500 dark:text-gray-400">No analytics data available</p>
        </div>
      )}
    </div>
  )
}

