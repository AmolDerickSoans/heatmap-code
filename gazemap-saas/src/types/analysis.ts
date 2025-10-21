// Analysis-specific types for GazeMap - Aligned with backend AnalysisResult

export interface AnalysisData {
  analysis_id: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  heatmap_url: string
  element_scores: ElementScore[]
  focal_points: number[][]
  scan_path: number[][]
  metrics: AttentionMetrics
  processing_time_ms: number
  created_at: Date
}

export interface ElementScore {
  id: string
  type: string
  bounding_box: number[]
  importance_score: number
  is_interactive: boolean
  visual_prominence: number
  estimated_attention_weight: number
  description: string
  attention_score: number
}

export interface AttentionMetrics {
  average_attention: number
  attention_dispersion: number
  above_fold_attention: number
}

export interface CreateAnalysisRequest {
  image_url: string
}

export interface CreateAnalysisResponse {
  analysis_id: string
  status: string
}

export interface AnalysisStatusResponse {
  analysis_id: string
  status: 'pending' | 'processing' | 'completed' | 'failed'
  result?: AnalysisData
  error?: string
}