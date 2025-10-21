// Core types for GazeMap SaaS

export interface User {
  id: string
  email: string
  name?: string
  avatar?: string
  plan: 'free' | 'starter' | 'pro' | 'team'
  apiKey: string
  createdAt: Date
  updatedAt: Date
}

export interface Project {
  id: string
  name: string
  description?: string
  ownerId: string
  collaborators: string[]
  createdAt: Date
  updatedAt: Date
  versions: DesignVersion[]
  settings: ProjectSettings
}

export interface ProjectSettings {
  isPublic: boolean
  allowComments: boolean
  allowCollaboration: boolean
  autoSave: boolean
}

export interface DesignVersion {
  id: string
  projectId: string
  name: string
  description?: string
  imageUrl: string
  thumbnailUrl?: string
  analysisId?: string
  analysisResult?: AnalysisResult
  createdAt: Date
  createdBy: string
  parentVersionId?: string
  branchName?: string
  tags: string[]
}

export interface AnalysisResult {
  analysisId: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  heatmapUrl: string
  elementScores: ElementScore[]
  focalPoints: number[][]
  scanPath: number[][]
  metrics: AttentionMetrics
  processingTimeMs: number
  createdAt: Date
}

export interface ElementScore {
  id: string
  type: string
  boundingBox: number[]
  importanceScore: number
  isInteractive: boolean
  visualProminence: number
  estimatedAttentionWeight: number
  description: string
  attentionScore: number
}

export interface AttentionMetrics {
  averageAttention: number
  attentionDispersion: number
  aboveFoldAttention: number
}

export interface ComparisonResult {
  comparisonId: string
  status: string
  analysisA: AnalysisResult
  analysisB: AnalysisResult
  differences: Record<string, unknown>
  recommendations: string[]
}

export interface TimelineEvent {
  id: string
  type: 'version_created' | 'analysis_completed' | 'comment_added' | 'collaboration_joined'
  userId: string
  userName: string
  userAvatar?: string
  timestamp: Date
  data: Record<string, unknown>
  versionId?: string
}

export interface Comment {
  id: string
  versionId: string
  userId: string
  userName: string
  userAvatar?: string
  content: string
  position: { x: number; y: number }
  createdAt: Date
  replies: Comment[]
}

export interface CollaborationSession {
  sessionId: string
  projectId: string
  versionId: string
  participants: CollaborationParticipant[]
  cursors: Record<string, CursorPosition>
  lastActivity: Date
}

export interface CollaborationParticipant {
  userId: string
  userName: string
  userAvatar?: string
  color: string
  joinedAt: Date
  lastSeen: Date
  cursor?: CursorPosition
}

export interface CursorPosition {
  x: number
  y: number
  timestamp: Date
}

export interface CanvasState {
  zoom: number
  panX: number
  panY: number
  selectedElements: string[]
  tool: CanvasTool
  heatmapOpacity: number
  showElements: boolean
  showFocalPoints: boolean
  showScanPath: boolean
}

export type CanvasTool = 'select' | 'pan' | 'zoom' | 'comment' | 'measure' | 'paint'

export interface ExportOptions {
  format: 'png' | 'svg' | 'pdf' | 'json'
  includeHeatmap: boolean
  includeElements: boolean
  includeMetrics: boolean
  quality: 'low' | 'medium' | 'high'
  dimensions?: { width: number; height: number }
}

// API Response types
export interface ApiResponse<T> {
  success: boolean
  data?: T
  error?: string
  message?: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  pageSize: number
  hasMore: boolean
}

// Form types
export interface CreateProjectForm {
  name: string
  description?: string
  isPublic: boolean
}

export interface UploadDesignForm {
  file: File
  name: string
  description?: string
}

export interface AnalysisRequestForm {
  deviceType: 'desktop' | 'mobile' | 'tablet'
  uiType: 'webpage' | 'mobile_app' | 'dashboard' | 'email'
  includeScanPath: boolean
  includeElementScores: boolean
}

// Store types
export interface AppState {
  user: User | null
  projects: Project[] | null
  currentProject: Project | null
  currentVersion: DesignVersion | null
  canvas: CanvasState
  timeline: {
    events: TimelineEvent[]
    isLoading: boolean
  }
  collaboration: CollaborationSession | null
  ui: {
    sidebarOpen: boolean
    panelOpen: boolean
    theme: 'light' | 'dark'
  }
}