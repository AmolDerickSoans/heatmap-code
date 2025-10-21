import { CreateAnalysisRequest, CreateAnalysisResponse, AnalysisStatusResponse } from '@/types/analysis'
import { CreateProjectForm, Project, DesignVersion } from '@/types'

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

export async function uploadImage(file: File): Promise<string> {
  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch(`${API_BASE_URL}/api/v1/upload`, {
    method: 'POST',
    body: formData,
    headers: {
      'Authorization': `Bearer ${getApiKey()}`
    }
  })

  if (!response.ok) {
    throw new Error('Upload failed')
  }

  const data = await response.json()
  return data.url
}

export async function createAnalysis(params: CreateAnalysisRequest): Promise<CreateAnalysisResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/analyze`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${getApiKey()}`
    },
    body: JSON.stringify(params)
  })

  if (!response.ok) {
    throw new Error('Analysis creation failed')
  }

  return response.json()
}

export async function getAnalysis(analysisId: string): Promise<AnalysisStatusResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/analyze/${analysisId}`, {
    headers: {
      'Authorization': `Bearer ${getApiKey()}`
    }
  })

  if (!response.ok) {
    throw new Error('Failed to fetch analysis')
  }

  const data = await response.json()

  // Transform backend response to match frontend types
  if (data.status === 'completed' && data.result) {
    return {
      analysis_id: data.analysis_id,
      status: data.status,
      result: {
        analysis_id: data.result.analysis_id,
        status: data.result.status,
        heatmap_url: data.result.heatmap_url,
        element_scores: data.result.element_scores,
        focal_points: data.result.focal_points,
        scan_path: data.result.scan_path || [],
        metrics: data.result.metrics,
        processing_time_ms: data.result.processing_time_ms,
        created_at: new Date(data.result.created_at)
      },
      error: data.error
    }
  }

  return data
}

// Project API functions
export async function createProject(data: CreateProjectForm): Promise<Project> {
  const response = await fetch(`${API_BASE_URL}/api/v1/projects`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${getApiKey()}`
    },
    body: JSON.stringify(data)
  })

  if (!response.ok) {
    throw new Error('Failed to create project')
  }

  return response.json()
}

export async function getProjects(): Promise<Project[]> {
  const response = await fetch(`${API_BASE_URL}/api/v1/projects`, {
    headers: {
      'Authorization': `Bearer ${getApiKey()}`
    }
  })

  if (!response.ok) {
    throw new Error('Failed to fetch projects')
  }

  return response.json()
}

export async function getProject(id: string): Promise<Project> {
  const response = await fetch(`${API_BASE_URL}/api/v1/projects/${id}`, {
    headers: {
      'Authorization': `Bearer ${getApiKey()}`
    }
  })

  if (!response.ok) {
    throw new Error('Failed to fetch project')
  }

  return response.json()
}

export async function updateProject(id: string, data: Partial<CreateProjectForm>): Promise<Project> {
  const response = await fetch(`${API_BASE_URL}/api/v1/projects/${id}`, {
    method: 'PUT',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${getApiKey()}`
    },
    body: JSON.stringify(data)
  })

  if (!response.ok) {
    throw new Error('Failed to update project')
  }

  return response.json()
}

export async function deleteProject(id: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/api/v1/projects/${id}`, {
    method: 'DELETE',
    headers: {
      'Authorization': `Bearer ${getApiKey()}`
    }
  })

  if (!response.ok) {
    throw new Error('Failed to delete project')
  }
}

export async function createVersion(projectId: string, data: {
  name: string
  description?: string
  image_url: string
  parent_version_id?: string
  branch_name?: string
  tags?: string[]
}): Promise<DesignVersion> {
  const response = await fetch(`${API_BASE_URL}/api/v1/projects/${projectId}/versions`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${getApiKey()}`
    },
    body: JSON.stringify(data)
  })

  if (!response.ok) {
    throw new Error('Failed to create version')
  }

  return response.json()
}

export async function getVersions(projectId: string): Promise<DesignVersion[]> {
  const response = await fetch(`${API_BASE_URL}/api/v1/projects/${projectId}/versions`, {
    headers: {
      'Authorization': `Bearer ${getApiKey()}`
    }
  })

  if (!response.ok) {
    throw new Error('Failed to fetch versions')
  }

  return response.json()
}

export async function analyzeVersion(projectId: string, versionId: string, params: CreateAnalysisRequest): Promise<{ analysis_id: string; status: string }> {
  const response = await fetch(`${API_BASE_URL}/api/v1/projects/${projectId}/versions/${versionId}/analyze`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${getApiKey()}`
    },
    body: JSON.stringify(params)
  })

  if (!response.ok) {
    throw new Error('Failed to start version analysis')
  }

  return response.json()
}

export async function getVersionAnalysis(projectId: string, versionId: string): Promise<AnalysisResult | null> {
  const response = await fetch(`${API_BASE_URL}/api/v1/projects/${projectId}/versions/${versionId}/analysis`, {
    headers: {
      'Authorization': `Bearer ${getApiKey()}`
    }
  })

  if (!response.ok) {
    if (response.status === 404) {
      return null // No analysis available
    }
    throw new Error('Failed to fetch version analysis')
  }

  return response.json()
}

export async function compareVersions(projectId: string, versionAId: string, versionBId: string): Promise<{
  comparison_id: string;
  version_a_id: string;
  version_b_id: string;
  differences: Record<string, unknown>;
  recommendations: string[];
}> {
  const response = await fetch(`${API_BASE_URL}/api/v1/projects/${projectId}/compare-versions`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${getApiKey()}`
    },
    body: JSON.stringify({
      version_a_id: versionAId,
      version_b_id: versionBId
    })
  })

  if (!response.ok) {
    throw new Error('Failed to compare versions')
  }

  return response.json()
}

function getApiKey(): string {
  // For development, use a default API key
  // In production, this should come from user authentication
  const storedKey = localStorage.getItem('api_key')
  if (storedKey) return storedKey

  // Default development key - in production this should be properly managed
  const defaultKey = 'dev_api_key_123'
  localStorage.setItem('api_key', defaultKey)
  return defaultKey
}

// Function to set API key (for future authentication system)
export function setApiKey(apiKey: string): void {
  localStorage.setItem('api_key', apiKey)
}
