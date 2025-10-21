'use client'

import { useState, useEffect, useRef } from 'react'
import { usePathname } from 'next/navigation'
import HeatmapComponent from '@/components/heatmap/Heatmap'
import ImageUpload from '@/components/editor/ImageUpload'
import VersionComparison from '@/components/projects/VersionComparison'
import AnalysisHistory from '@/components/projects/AnalysisHistory'
import { PresenceIndicator } from '@/components/collaboration/PresenceIndicator'
import { CursorOverlay } from '@/components/collaboration/CursorOverlay'
import { CommentThread } from '@/components/collaboration/CommentThread'
import { getProject, getVersions, createVersion, getVersionAnalysis } from '@/lib/api'
import { Project, DesignVersion, AnalysisResult } from '@/types'
import { Loader2, Plus, Eye, BarChart3, Users, MessageSquare } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'

export default function ProjectPage() {
  const pathname = usePathname()
  const projectId = pathname?.split('/').pop()
  const [project, setProject] = useState<Project | null>(null)
  const [versions, setVersions] = useState<DesignVersion[]>([])
  const [versionAnalyses, setVersionAnalyses] = useState<Record<string, AnalysisResult>>({})
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [selectedVersions, setSelectedVersions] = useState<string[]>([])
  const [image, setImage] = useState<File | null>(null)
  const [activeVersion, setActiveVersion] = useState<DesignVersion | null>(null)
  const [collaborationMode, setCollaborationMode] = useState(false)
  const designContainerRef = useRef<HTMLDivElement>(null)

  // Mock current user ID - in real app this would come from auth
  const currentUserId = 'user_123'

  useEffect(() => {
    if (projectId) {
      const fetchData = async () => {
        try {
          const [projectData, versionsData] = await Promise.all([
            getProject(projectId),
            getVersions(projectId)
          ])
          setProject(projectData)
          setVersions(versionsData)

          // Load analyses for versions that have them
          const analyses: Record<string, AnalysisResult> = {}
          for (const version of versionsData) {
            if (version.analysisId) {
              try {
                const analysis = await getVersionAnalysis(projectId, version.id)
                if (analysis) {
                  analyses[version.id] = analysis
                }
              } catch (err) {
                console.error(`Failed to load analysis for version ${version.id}:`, err)
              }
            }
          }
          setVersionAnalyses(analyses)
        } catch (err) {
          setError(err instanceof Error ? err.message : 'Failed to load project')
        } finally {
          setLoading(false)
        }
      }

      fetchData()
    }
  }, [projectId])

  const handleImageUpload = async (file: File) => {
    setImage(file)

    if (projectId) {
      try {
        // This would normally upload the image first and get a URL
        const imageUrl = URL.createObjectURL(file) // Temporary for demo

        const newVersion = await createVersion(projectId, {
          name: `Version ${versions.length + 1}`,
          description: 'Created via image upload',
          image_url: imageUrl
        })

        // Refresh versions
        const updatedVersions = await getVersions(projectId)
        setVersions(updatedVersions)
      } catch (err) {
        console.error('Failed to create version:', err)
      }
    }
  }

  const getAnalysisStatus = (version: DesignVersion) => {
    if (versionAnalyses[version.id]) {
      return versionAnalyses[version.id].status
    }
    return 'none'
  }

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'completed':
        return <Badge className="bg-green-100 text-green-800">Analyzed</Badge>
      case 'processing':
        return <Badge className="bg-blue-100 text-blue-800">Processing</Badge>
      case 'failed':
        return <Badge variant="destructive">Failed</Badge>
      default:
        return <Badge variant="outline">Not Analyzed</Badge>
    }
  }

  const handleVersionSelect = (versionId: string) => {
    setSelectedVersions(prev => {
      if (prev.includes(versionId)) {
        return prev.filter(id => id !== versionId)
      } else if (prev.length < 2) {
        return [...prev, versionId]
      }
      return [prev[1], versionId] // Keep only last 2
    })
  }

  const handleCollaborateSelect = (version: DesignVersion) => {
    setActiveVersion(version)
    // Switch to collaborate tab
    const collaborateTab = document.querySelector('[data-value="collaborate"]') as HTMLElement
    if (collaborateTab) {
      collaborateTab.click()
    }
  }
      }

      fetchData()
    }
  }, [projectId])

  const handleImageUpload = async (file: File) => {
    setImage(file)

    // TODO: Upload image and create version
    // For now, just set the image
    if (projectId) {
      try {
        // This would normally upload the image first and get a URL
        const imageUrl = URL.createObjectURL(file) // Temporary for demo

        await createVersion(projectId, {
          name: `Version ${versions.length + 1}`,
          description: 'Uploaded via image upload',
          image_url: imageUrl
        })

        // Refresh versions
        const updatedVersions = await getVersions(projectId)
        setVersions(updatedVersions)
      } catch (err) {
        console.error('Failed to create version:', err)
      }
    }
  }

  if (loading) {
    return <div className="min-h-screen flex items-center justify-center">Loading...</div>
  }

  if (error) {
    return <div className="min-h-screen flex items-center justify-center">Error: {error}</div>
  }

  if (!project) {
    return <div className="min-h-screen flex items-center justify-center">Project not found</div>
  }

  return (
    <div className="min-h-screen bg-background p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-foreground">{project?.name}</h1>
        <p className="text-muted-foreground">{project?.description}</p>
      </div>

      <Tabs defaultValue="versions" className="w-full">
        <TabsList className="grid w-full grid-cols-5">
          <TabsTrigger value="versions">Versions</TabsTrigger>
          <TabsTrigger value="compare" disabled={selectedVersions.length !== 2}>
            Compare ({selectedVersions.length}/2)
          </TabsTrigger>
          <TabsTrigger value="collaborate" disabled={!activeVersion}>
            <Users className="w-4 h-4 mr-2" />
            Collaborate
          </TabsTrigger>
          <TabsTrigger value="upload">Upload New</TabsTrigger>
          <TabsTrigger value="analytics">Analytics</TabsTrigger>
        </TabsList>

        <TabsContent value="versions" className="space-y-6">
          <div className="flex items-center justify-between">
            <h2 className="text-2xl font-bold">Design Versions</h2>
            <Button onClick={() => document.querySelector('[data-value="upload"]')?.click()}>
              <Plus className="w-4 h-4 mr-2" />
              New Version
            </Button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {versions.map((version) => (
              <Card key={version.id} className={`cursor-pointer transition-all ${
                selectedVersions.includes(version.id) ? 'ring-2 ring-primary' : ''
              }`} onClick={() => handleVersionSelect(version.id)}>
                <CardHeader className="pb-3">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <CardTitle className="text-lg">{version.name}</CardTitle>
                      <p className="text-sm text-muted-foreground mt-1">
                        {version.description || 'No description'}
                      </p>
                    </div>
                    {getStatusBadge(getAnalysisStatus(version))}
                  </div>
                </CardHeader>

                <CardContent>
                  <div className="aspect-video bg-muted rounded-lg mb-4 flex items-center justify-center overflow-hidden">
                    <img
                      src={version.imageUrl}
                      alt={version.name}
                      className="max-w-full max-h-full object-contain"
                    />
                  </div>

                  <div className="flex gap-2">
                    <Button variant="outline" size="sm" className="flex-1">
                      <Eye className="w-4 h-4 mr-2" />
                      View
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      className="flex-1"
                      onClick={(e) => {
                        e.stopPropagation()
                        handleCollaborateSelect(version)
                      }}
                    >
                      <Users className="w-4 h-4 mr-2" />
                      Collaborate
                    </Button>
                  </div>

                  {versionAnalyses[version.id] && (
                    <div className="mt-4 p-3 bg-muted rounded-lg">
                      <div className="grid grid-cols-2 gap-2 text-sm">
                        <div>
                          <span className="text-muted-foreground">Attention:</span>
                          <span className="font-medium ml-1">
                            {(versionAnalyses[version.id].metrics.averageAttention * 100).toFixed(1)}%
                          </span>
                        </div>
                        <div>
                          <span className="text-muted-foreground">Above Fold:</span>
                          <span className="font-medium ml-1">
                            {(versionAnalyses[version.id].metrics.aboveFoldAttention * 100).toFixed(1)}%
                          </span>
                        </div>
                      </div>
                    </div>
                  )}
                </CardContent>
              </Card>
            ))}
          </div>

          {versions.length === 0 && (
            <div className="text-center py-12">
              <p className="text-muted-foreground mb-4">No versions yet. Upload your first design!</p>
              <Button onClick={() => document.querySelector('[data-value="upload"]')?.click()}>
                <Plus className="w-4 h-4 mr-2" />
                Create First Version
              </Button>
            </div>
          )}
        </TabsContent>

        <TabsContent value="compare" className="space-y-6">
          {selectedVersions.length === 2 && (
            <VersionComparison
              versionA={versions.find(v => v.id === selectedVersions[0])!}
              versionB={versions.find(v => v.id === selectedVersions[1])!}
              analysisA={versionAnalyses[selectedVersions[0]]}
              analysisB={versionAnalyses[selectedVersions[1]]}
            />
          )}
        </TabsContent>

        <TabsContent value="collaborate" className="space-y-6">
          {activeVersion && (
            <div className="space-y-6">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-2xl font-bold">Collaborate on {activeVersion.name}</h2>
                  <p className="text-muted-foreground">Real-time collaboration with live cursors and comments</p>
                </div>
                <PresenceIndicator
                  projectId={projectId!}
                  currentUserId={currentUserId}
                />
              </div>

              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <MessageSquare className="w-5 h-5 mr-2" />
                    Design Review Session
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div
                    ref={designContainerRef}
                    className="relative border rounded-lg overflow-hidden bg-muted"
                    style={{ minHeight: '600px' }}
                  >
                    {/* Design image */}
                    <img
                      src={activeVersion.imageUrl}
                      alt={activeVersion.name}
                      className="w-full h-auto object-contain"
                      style={{ maxHeight: '600px' }}
                    />

                    {/* Collaboration overlays */}
                    <CursorOverlay
                      projectId={projectId!}
                      currentUserId={currentUserId}
                      containerRef={designContainerRef}
                    />

                    <CommentThread
                      projectId={projectId!}
                      versionId={activeVersion.id}
                      currentUserId={currentUserId}
                      containerRef={designContainerRef}
                    />
                  </div>

                  <div className="mt-4 p-4 bg-blue-50 rounded-lg">
                    <h4 className="font-semibold text-blue-900 mb-2">Collaboration Tips:</h4>
                    <ul className="text-sm text-blue-800 space-y-1">
                      <li>• Click anywhere on the design to add a comment</li>
                      <li>• Move your mouse to share your cursor with others</li>
                      <li>• Click on comment markers to view threaded discussions</li>
                      <li>• See who's online in the presence indicator above</li>
                    </ul>
                  </div>
                </CardContent>
              </Card>
            </div>
          )}
        </TabsContent>

        <TabsContent value="upload" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Upload New Design Version</CardTitle>
            </CardHeader>
            <CardContent>
              <ImageUpload onImageUpload={handleImageUpload} />
              {image && (
                <div className="mt-4">
                  <h3 className="font-semibold mb-2">Preview</h3>
                  <img
                    src={URL.createObjectURL(image)}
                    alt="Uploaded design"
                    className="max-w-full h-auto rounded-lg border"
                  />
                </div>
              )}
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="analytics" className="space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {versions.map((version) => (
              <AnalysisHistory
                key={version.id}
                version={version}
                analyses={versionAnalyses[version.id] ? [versionAnalyses[version.id]] : []}
              />
            ))}
          </div>
        </TabsContent>
      </Tabs>
    </div>
  )
}
