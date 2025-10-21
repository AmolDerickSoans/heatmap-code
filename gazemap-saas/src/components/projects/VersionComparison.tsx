'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { DesignVersion, AnalysisResult } from '@/types'
import { compareVersions } from '@/lib/api'
import { Loader2, TrendingUp, TrendingDown, Minus } from 'lucide-react'

interface VersionComparisonProps {
  versionA: DesignVersion
  versionB: DesignVersion
  analysisA?: AnalysisResult
  analysisB?: AnalysisResult
}

interface ComparisonData {
  comparison_id: string
  version_a_id: string
  version_b_id: string
  differences: Record<string, number>
  recommendations: string[]
}

export default function VersionComparison({
  versionA,
  versionB,
  analysisA,
  analysisB
}: VersionComparisonProps) {
  const [comparison, setComparison] = useState<ComparisonData | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    const loadComparison = async () => {
      if (!versionA.projectId) return

      setLoading(true)
      setError(null)

      try {
        const data = await compareVersions(versionA.projectId, versionA.id, versionB.id)
        setComparison(data)
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load comparison')
      } finally {
        setLoading(false)
      }
    }

    loadComparison()
  }, [versionA, versionB])

  const getDifferenceIcon = (value: number) => {
    if (value > 0.05) return <TrendingUp className="w-4 h-4 text-green-500" />
    if (value < -0.05) return <TrendingDown className="w-4 h-4 text-red-500" />
    return <Minus className="w-4 h-4 text-gray-500" />
  }

  const getDifferenceColor = (value: number) => {
    if (value > 0.05) return 'text-green-600'
    if (value < -0.05) return 'text-red-600'
    return 'text-gray-600'
  }

  if (loading) {
    return (
      <Card>
        <CardContent className="flex items-center justify-center py-8">
          <Loader2 className="w-6 h-6 animate-spin mr-2" />
          Loading comparison...
        </CardContent>
      </Card>
    )
  }

  if (error) {
    return (
      <Card>
        <CardContent className="py-8">
          <p className="text-red-500 text-center">{error}</p>
        </CardContent>
      </Card>
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Version Comparison</CardTitle>
        <div className="flex items-center gap-4 text-sm text-muted-foreground">
          <span>{versionA.name}</span>
          <span>vs</span>
          <span>{versionB.name}</span>
        </div>
      </CardHeader>
      <CardContent>
        <Tabs defaultValue="overview" className="w-full">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="heatmaps">Heatmaps</TabsTrigger>
            <TabsTrigger value="insights">Insights</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              {/* Version A */}
              <div className="space-y-2">
                <h3 className="font-semibold">{versionA.name}</h3>
                <div className="aspect-video bg-muted rounded-lg flex items-center justify-center">
                  <img
                    src={versionA.imageUrl}
                    alt={versionA.name}
                    className="max-w-full max-h-full object-contain rounded"
                  />
                </div>
                {analysisA && (
                  <div className="text-sm space-y-1">
                    <div>Avg Attention: {(analysisA.metrics.averageAttention * 100).toFixed(1)}%</div>
                    <div>Above Fold: {(analysisA.metrics.aboveFoldAttention * 100).toFixed(1)}%</div>
                  </div>
                )}
              </div>

              {/* Version B */}
              <div className="space-y-2">
                <h3 className="font-semibold">{versionB.name}</h3>
                <div className="aspect-video bg-muted rounded-lg flex items-center justify-center">
                  <img
                    src={versionB.imageUrl}
                    alt={versionB.name}
                    className="max-w-full max-h-full object-contain rounded"
                  />
                </div>
                {analysisB && (
                  <div className="text-sm space-y-1">
                    <div>Avg Attention: {(analysisB.metrics.averageAttention * 100).toFixed(1)}%</div>
                    <div>Above Fold: {(analysisB.metrics.aboveFoldAttention * 100).toFixed(1)}%</div>
                  </div>
                )}
              </div>
            </div>

            {/* Comparison Metrics */}
            {comparison && (
              <div className="space-y-2">
                <h4 className="font-semibold">Key Differences</h4>
                {Object.entries(comparison.differences).map(([key, value]) => (
                  <div key={key} className="flex items-center justify-between p-2 bg-muted rounded">
                    <span className="capitalize">{key.replace(/_/g, ' ')}</span>
                    <div className="flex items-center gap-2">
                      {getDifferenceIcon(value as number)}
                      <span className={getDifferenceColor(value as number)}>
                        {typeof value === 'number' ? value.toFixed(2) : value}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </TabsContent>

          <TabsContent value="heatmaps" className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <h3 className="font-semibold mb-2">{versionA.name} Heatmap</h3>
                {analysisA?.heatmapUrl ? (
                  <div className="relative">
                    <img
                      src={versionA.imageUrl}
                      alt={versionA.name}
                      className="w-full rounded opacity-50"
                    />
                    <img
                      src={analysisA.heatmapUrl}
                      alt={`${versionA.name} heatmap`}
                      className="absolute top-0 left-0 w-full h-full object-cover rounded opacity-70"
                    />
                  </div>
                ) : (
                  <div className="aspect-video bg-muted rounded flex items-center justify-center">
                    <span className="text-muted-foreground">No analysis available</span>
                  </div>
                )}
              </div>

              <div>
                <h3 className="font-semibold mb-2">{versionB.name} Heatmap</h3>
                {analysisB?.heatmapUrl ? (
                  <div className="relative">
                    <img
                      src={versionB.imageUrl}
                      alt={versionB.name}
                      className="w-full rounded opacity-50"
                    />
                    <img
                      src={analysisB.heatmapUrl}
                      alt={`${versionB.name} heatmap`}
                      className="absolute top-0 left-0 w-full h-full object-cover rounded opacity-70"
                    />
                  </div>
                ) : (
                  <div className="aspect-video bg-muted rounded flex items-center justify-center">
                    <span className="text-muted-foreground">No analysis available</span>
                  </div>
                )}
              </div>
            </div>
          </TabsContent>

          <TabsContent value="insights" className="space-y-4">
            {comparison?.recommendations && comparison.recommendations.length > 0 ? (
              <div className="space-y-2">
                <h4 className="font-semibold">Recommendations</h4>
                {comparison.recommendations.map((rec, index) => (
                  <div key={index} className="p-3 bg-blue-50 border border-blue-200 rounded">
                    <p className="text-blue-800">{rec}</p>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-muted-foreground">No recommendations available</p>
            )}
          </TabsContent>
        </Tabs>
      </CardContent>
    </Card>
  )
}