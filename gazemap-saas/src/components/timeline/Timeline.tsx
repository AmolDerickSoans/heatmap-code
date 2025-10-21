'use client'

import React, { useState, useRef, useEffect } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { Card, CardContent } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import {
  ChevronLeft,
  ChevronRight,
  Play,
  Pause,
  ZoomIn,
  ZoomOut,
  GitBranch,
  Eye,
  TrendingUp,
  Calendar,
  User,
  MessageSquare
} from 'lucide-react'
import { cn } from '@/lib/utils'
import type { DesignVersion, TimelineEvent } from '@/types'

interface TimelineProps {
  versions: DesignVersion[]
  events: TimelineEvent[]
  currentVersionId?: string
  onVersionSelect: (version: DesignVersion) => void
  onBranchCreate?: (fromVersionId: string) => void
  className?: string
}

interface TimelineMetrics {
  attentionScore: number
  changePercentage: number
  elementCount: number
  collaborators: number
}

export function Timeline({
  versions,
  events,
  currentVersionId,
  onVersionSelect,
  onBranchCreate,
  className
}: TimelineProps) {
  const [selectedVersion, setSelectedVersion] = useState<DesignVersion | null>(null)
  const [isPlaying, setIsPlaying] = useState(false)
  const [zoom, setZoom] = useState(1)
  const [scrollPosition, setScrollPosition] = useState(0)
  const timelineRef = useRef<HTMLDivElement>(null)

  // Sort versions by creation date
  const sortedVersions = [...versions].sort((a, b) =>
    new Date(a.createdAt).getTime() - new Date(b.createdAt).getTime()
  )

  // Calculate metrics for each version
  const getVersionMetrics = (version: DesignVersion): TimelineMetrics => {
    const analysis = version.analysisResult
    return {
      attentionScore: analysis?.metrics.averageAttention ? analysis.metrics.averageAttention * 100 : 0,
      changePercentage: Math.random() * 20 - 10, // Mock change percentage
      elementCount: analysis?.elementScores.length || 0,
      collaborators: Math.floor(Math.random() * 5) + 1 // Mock collaborators
    }
  }

  // Auto-play functionality
  useEffect(() => {
    if (!isPlaying) return

    const interval = setInterval(() => {
      const currentIndex = sortedVersions.findIndex(v => v.id === currentVersionId)
      const nextIndex = (currentIndex + 1) % sortedVersions.length
      const nextVersion = sortedVersions[nextIndex]
      onVersionSelect(nextVersion)
    }, 2000)

    return () => clearInterval(interval)
  }, [isPlaying, currentVersionId, sortedVersions, onVersionSelect])

  const handleVersionClick = (version: DesignVersion) => {
    setSelectedVersion(version)
    onVersionSelect(version)
  }

  const handleZoom = (direction: 'in' | 'out') => {
    setZoom(prev => Math.max(0.5, Math.min(2, prev + (direction === 'in' ? 0.2 : -0.2))))
  }

  const scrollTimeline = (direction: 'left' | 'right') => {
    if (timelineRef.current) {
      const scrollAmount = 300
      const newPosition = direction === 'left'
        ? Math.max(0, scrollPosition - scrollAmount)
        : scrollPosition + scrollAmount

      timelineRef.current.scrollTo({ left: newPosition, behavior: 'smooth' })
      setScrollPosition(newPosition)
    }
  }

  return (
    <div className={cn("bg-card border rounded-lg p-6", className)}>
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-semibold flex items-center gap-2">
            <Calendar className="w-5 h-5" />
            Design Evolution Timeline
          </h3>
          <p className="text-sm text-muted-foreground">
            {versions.length} versions • Track attention improvements over time
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => handleZoom('out')}
            disabled={zoom <= 0.5}
          >
            <ZoomOut className="w-4 h-4" />
          </Button>
          <span className="text-sm text-muted-foreground min-w-[3rem] text-center">
            {Math.round(zoom * 100)}%
          </span>
          <Button
            variant="outline"
            size="sm"
            onClick={() => handleZoom('in')}
            disabled={zoom >= 2}
          >
            <ZoomIn className="w-4 h-4" />
          </Button>

          <Button
            variant="outline"
            size="sm"
            onClick={() => setIsPlaying(!isPlaying)}
          >
            {isPlaying ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
          </Button>
        </div>
      </div>

      {/* Timeline Container */}
      <div className="relative">
        {/* Navigation Arrows */}
        <Button
          variant="ghost"
          size="sm"
          className="absolute left-0 top-1/2 -translate-y-1/2 z-10 bg-background/80 backdrop-blur"
          onClick={() => scrollTimeline('left')}
        >
          <ChevronLeft className="w-4 h-4" />
        </Button>

        <Button
          variant="ghost"
          size="sm"
          className="absolute right-0 top-1/2 -translate-y-1/2 z-10 bg-background/80 backdrop-blur"
          onClick={() => scrollTimeline('right')}
        >
          <ChevronRight className="w-4 h-4" />
        </Button>

        {/* Timeline */}
        <div
          ref={timelineRef}
          className="overflow-x-auto pb-4"
          style={{ scrollbarWidth: 'thin' }}
        >
          <div
            className="flex gap-6 min-w-max px-8"
            style={{ transform: `scale(${zoom})`, transformOrigin: 'top left' }}
          >
            {sortedVersions.map((version, index) => {
              const metrics = getVersionMetrics(version)
              const isSelected = version.id === currentVersionId
              const isCurrent = version.id === currentVersionId

              return (
                <motion.div
                  key={version.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.1 }}
                  className="flex flex-col items-center min-w-[280px]"
                >
                  {/* Version Node */}
                  <motion.div
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                  >
                    <Card
                      className={cn(
                        "w-64 cursor-pointer transition-all duration-200 hover:shadow-lg",
                        isSelected && "ring-2 ring-primary",
                        isCurrent && "bg-primary/5"
                      )}
                      onClick={() => handleVersionClick(version)}
                    >
                      <CardContent className="p-4">
                        {/* Version Header */}
                        <div className="flex items-center justify-between mb-3">
                          <div className="flex items-center gap-2">
                            <div className={cn(
                              "w-3 h-3 rounded-full",
                              isCurrent ? "bg-primary" : "bg-muted-foreground"
                            )} />
                            <span className="text-sm font-medium">v{index + 1}</span>
                          </div>
                          {version.branchName && (
                            <Badge variant="secondary" className="text-xs">
                              <GitBranch className="w-3 h-3 mr-1" />
                              {version.branchName}
                            </Badge>
                          )}
                        </div>

                        {/* Thumbnail with Mini Heatmap */}
                        <div className="aspect-video bg-muted rounded-md mb-3 relative overflow-hidden group">
                          {/* Base design image placeholder */}
                          <div className="w-full h-full bg-gradient-to-br from-blue-50 to-purple-50 dark:from-blue-950 dark:to-purple-950 flex items-center justify-center">
                            <Eye className="w-8 h-8 text-muted-foreground" />
                          </div>

                          {/* Mini heatmap overlay */}
                          {version.analysisResult?.heatmapUrl && (
                            <div className="absolute inset-0 opacity-60 group-hover:opacity-80 transition-opacity">
                              <div className="w-full h-full bg-gradient-to-r from-red-500/20 via-yellow-500/30 to-blue-500/20 rounded-md relative">
                                {/* Simulated heatmap dots based on focal points */}
                                {version.analysisResult.focalPoints.slice(0, 5).map((point, idx) => (
                                  <div
                                    key={idx}
                                    className="absolute w-2 h-2 bg-red-500 rounded-full animate-pulse"
                                    style={{
                                      left: `${(point[0] / 800) * 100}%`,
                                      top: `${(point[1] / 600) * 100}%`,
                                      animationDelay: `${idx * 0.2}s`
                                    }}
                                  />
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Heatmap toggle indicator */}
                          <div className="absolute top-2 right-2">
                            <div className="w-2 h-2 bg-red-500 rounded-full shadow-sm" />
                          </div>
                        </div>

                        {/* Version Info */}
                        <div className="space-y-2">
                          <h4 className="font-medium text-sm line-clamp-2">
                            {version.name}
                          </h4>

                           {/* Metrics */}
                           <div className="space-y-2">
                             <div className="grid grid-cols-2 gap-2 text-xs">
                               <div className="flex items-center gap-1">
                                 <TrendingUp className="w-3 h-3 text-green-500" />
                                 <span className={cn(
                                   metrics.changePercentage >= 0 ? "text-green-600" : "text-red-600"
                                 )}>
                                   {metrics.changePercentage >= 0 ? '+' : ''}{metrics.changePercentage.toFixed(1)}%
                                 </span>
                               </div>
                               <div className="flex items-center gap-1">
                                 <Eye className="w-3 h-3" />
                                 <span>{metrics.attentionScore.toFixed(0)}%</span>
                               </div>
                             </div>

                             {/* Mini evolution chart */}
                             <div className="flex items-end gap-1 h-4">
                               {[0.6, 0.65, 0.72, 0.78].slice(0, Math.min(4, index + 1)).map((value, chartIdx) => (
                                 <div
                                   key={chartIdx}
                                   className={cn(
                                     "flex-1 rounded-sm transition-colors",
                                     chartIdx === index ? "bg-primary" : "bg-muted-foreground/30"
                                   )}
                                   style={{ height: `${value * 100}%` }}
                                 />
                               ))}
                             </div>
                           </div>

                          {/* Collaborators */}
                          <div className="flex items-center gap-1 text-xs text-muted-foreground">
                            <User className="w-3 h-3" />
                            <span>{metrics.collaborators} collaborators</span>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  </motion.div>

                  {/* Connection Line */}
                  {index < sortedVersions.length - 1 && (
                    <div className="flex items-center mt-4">
                      <div className="h-px bg-border flex-1" />
                      <div className="w-2 h-2 bg-muted-foreground rounded-full mx-2" />
                      <div className="h-px bg-border flex-1" />
                    </div>
                  )}
                </motion.div>
              )
            })}
          </div>
        </div>
      </div>

      {/* Timeline Events */}
      {events.length > 0 && (
        <div className="mt-6">
          <h4 className="text-sm font-medium mb-3 flex items-center gap-2">
            <Calendar className="w-4 h-4" />
            Recent Activity
          </h4>
          <div className="space-y-2 max-h-40 overflow-y-auto">
            {events.slice(-5).reverse().map((event) => (
              <div key={event.id} className="flex items-center gap-3 text-sm">
                <div className="w-6 h-6 bg-muted rounded-full flex items-center justify-center flex-shrink-0">
                  {event.type === 'version_created' && <GitBranch className="w-3 h-3" />}
                  {event.type === 'analysis_completed' && <TrendingUp className="w-3 h-3" />}
                  {event.type === 'comment_added' && <MessageSquare className="w-3 h-3" />}
                  {event.type === 'collaboration_joined' && <User className="w-3 h-3" />}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-muted-foreground">
                    <span className="font-medium text-foreground">{event.userName}</span>
                    {' '}
                    {event.type === 'version_created' && 'created version'}
                    {event.type === 'analysis_completed' && 'completed analysis for'}
                    {event.type === 'comment_added' && 'added a comment to'}
                    {event.type === 'collaboration_joined' && 'joined the project'}
                    {' '}
                    {event.versionId && (
                      <span className="text-primary">
                        v{sortedVersions.findIndex(v => v.id === event.versionId) + 1}
                      </span>
                    )}
                  </p>
                </div>
                <span className="text-xs text-muted-foreground flex-shrink-0">
                  {event.timestamp.toLocaleDateString()}
                </span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Version Details Panel */}
      <AnimatePresence>
        {selectedVersion && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="mt-6 border-t pt-6"
          >
            <div className="flex items-center justify-between">
              <div>
                <h4 className="font-medium">{selectedVersion.name}</h4>
                <p className="text-sm text-muted-foreground">
                  Created {new Date(selectedVersion.createdAt).toLocaleDateString()}
                </p>
              </div>
              <div className="flex gap-2">
                {onBranchCreate && (
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => onBranchCreate(selectedVersion.id)}
                  >
                    <GitBranch className="w-4 h-4 mr-2" />
                    Create Branch
                  </Button>
                )}
                <Button size="sm" onClick={() => onVersionSelect(selectedVersion)}>
                  Open Version
                </Button>
              </div>
            </div>

            {selectedVersion.description && (
              <p className="text-sm mt-2">{selectedVersion.description}</p>
            )}

            {/* Tags */}
            {selectedVersion.tags.length > 0 && (
              <div className="flex flex-wrap gap-1 mt-3">
                {selectedVersion.tags.map((tag) => (
                  <Badge key={tag} variant="secondary" className="text-xs">
                    {tag}
                  </Badge>
                ))}
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}