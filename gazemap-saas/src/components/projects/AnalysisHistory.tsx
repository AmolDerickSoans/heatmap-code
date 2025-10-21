'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Timeline, TimelineItem, TimelineContent, TimelineDot, TimelineConnector } from '@/components/timeline/Timeline'
import { DesignVersion, AnalysisResult } from '@/types'
import { getVersionAnalysis, analyzeVersion } from '@/lib/api'
import { Loader2, Play, CheckCircle, XCircle, Clock } from 'lucide-react'
import { formatDistanceToNow } from 'date-fns'

interface AnalysisHistoryProps {
  version: DesignVersion
  analyses?: AnalysisResult[]
}

export default function AnalysisHistory({ version, analyses: initialAnalyses }: AnalysisHistoryProps) {
  const [analyses, setAnalyses] = useState<AnalysisResult[]>(initialAnalyses || [])
  const [loading, setLoading] = useState(false)
  const [runningAnalysis, setRunningAnalysis] = useState(false)

  useEffect(() => {
    const loadAnalyses = async () => {
      if (!version.projectId) return

      setLoading(true)
      try {
        const analysis = await getVersionAnalysis(version.projectId, version.id)
        if (analysis) {
          setAnalyses([analysis])
        }
      } catch (err) {
        console.error('Failed to load analysis:', err)
      } finally {
        setLoading(false)
      }
    }

    if (!initialAnalyses) {
      loadAnalyses()
    }
  }, [version, initialAnalyses])

  const handleRunAnalysis = async () => {
    if (!version.projectId) return

    setRunningAnalysis(true)
    try {
      await analyzeVersion(version.projectId, version.id, {
        image_url: version.imageUrl
      })

      // Refresh analysis after a delay
      setTimeout(async () => {
        const updatedAnalysis = await getVersionAnalysis(version.projectId!, version.id)
        if (updatedAnalysis) {
          setAnalyses([updatedAnalysis])
        }
      }, 2000)

    } catch (err) {
      console.error('Failed to run analysis:', err)
    } finally {
      setRunningAnalysis(false)
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-4 h-4 text-green-500" />
      case 'failed':
        return <XCircle className="w-4 h-4 text-red-500" />
      case 'processing':
        return <Clock className="w-4 h-4 text-blue-500" />
      default:
        return <Clock className="w-4 h-4 text-gray-500" />
    }
  }

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'completed':
        return <Badge variant="default" className="bg-green-100 text-green-800">Completed</Badge>
      case 'failed':
        return <Badge variant="destructive">Failed</Badge>
      case 'processing':
        return <Badge variant="secondary">Processing</Badge>
      default:
        return <Badge variant="outline">Pending</Badge>
    }
  }

  return (
    <Card>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle>Analysis History</CardTitle>
          <Button
            onClick={handleRunAnalysis}
            disabled={runningAnalysis}
            size="sm"
          >
            {runningAnalysis ? (
              <Loader2 className="w-4 h-4 animate-spin mr-2" />
            ) : (
              <Play className="w-4 h-4 mr-2" />
            )}
            Run Analysis
          </Button>
        </div>
      </CardHeader>
      <CardContent>
        {loading ? (
          <div className="flex items-center justify-center py-8">
            <Loader2 className="w-6 h-6 animate-spin mr-2" />
            Loading analysis history...
          </div>
        ) : analyses.length === 0 ? (
          <div className="text-center py-8">
            <p className="text-muted-foreground mb-4">No analyses have been run for this version yet.</p>
            <Button onClick={handleRunAnalysis} disabled={runningAnalysis}>
              {runningAnalysis ? (
                <Loader2 className="w-4 h-4 animate-spin mr-2" />
              ) : (
                <Play className="w-4 h-4 mr-2" />
              )}
              Run First Analysis
            </Button>
          </div>
        ) : (
          <Timeline>
            {analyses.map((analysis, index) => (
              <TimelineItem key={analysis.analysisId}>
                <TimelineDot>
                  {getStatusIcon(analysis.status)}
                </TimelineDot>
                <TimelineContent>
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <span className="font-medium">Analysis {index + 1}</span>
                      {getStatusBadge(analysis.status)}
                    </div>
                    <span className="text-sm text-muted-foreground">
                      {formatDistanceToNow(new Date(analysis.createdAt), { addSuffix: true })}
                    </span>
                  </div>

                  {analysis.status === 'completed' && (
                    <div className="grid grid-cols-3 gap-4 mb-4">
                      <div className="text-center">
                        <div className="text-2xl font-bold text-green-600">
                          {(analysis.metrics.averageAttention * 100).toFixed(1)}%
                        </div>
                        <div className="text-xs text-muted-foreground">Avg Attention</div>
                      </div>
                      <div className="text-center">
                        <div className="text-2xl font-bold text-blue-600">
                          {(analysis.metrics.aboveFoldAttention * 100).toFixed(1)}%
                        </div>
                        <div className="text-xs text-muted-foreground">Above Fold</div>
                      </div>
                      <div className="text-center">
                        <div className="text-2xl font-bold text-purple-600">
                          {analysis.processingTimeMs}ms
                        </div>
                        <div className="text-xs text-muted-foreground">Processing Time</div>
                      </div>
                    </div>
                  )}

                  {analysis.status === 'completed' && analysis.heatmapUrl && (
                    <div className="relative mb-4">
                      <img
                        src={version.imageUrl}
                        alt={version.name}
                        className="w-full rounded opacity-50"
                      />
                      <img
                        src={analysis.heatmapUrl}
                        alt="Heatmap overlay"
                        className="absolute top-0 left-0 w-full h-full object-cover rounded opacity-70"
                      />
                    </div>
                  )}

                  <div className="flex gap-2">
                    <Button variant="outline" size="sm">
                      View Details
                    </Button>
                    {analysis.status === 'completed' && (
                      <Button variant="outline" size="sm">
                        Download
                      </Button>
                    )}
                  </div>
                </TimelineContent>
                {index < analyses.length - 1 && <TimelineConnector />}
              </TimelineItem>
            ))}
          </Timeline>
        )}
      </CardContent>
    </Card>
  )
}