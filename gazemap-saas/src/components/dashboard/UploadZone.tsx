'use client'

import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { uploadImage, createAnalysis, getAnalysis, createVersion } from '@/lib/api'
import { DesignVersion } from '@/types'

interface UploadZoneProps {
  onAnalysisCreated: (analysisId: string) => void
  projectId?: string
  versionId?: string
  onVersionCreated?: (version: DesignVersion) => void
}

export function UploadZone({ onAnalysisCreated, projectId, versionId, onVersionCreated }: UploadZoneProps) {
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    if (acceptedFiles.length === 0) return

    setUploading(true)
    setError(null)

    try {
      const imageUrl = await uploadImage(acceptedFiles[0])

      let analysisVersionId = versionId

      // If we have a project but no version, create a new version first
      if (projectId && !versionId) {
        const version = await createVersion(projectId, {
          name: `Version ${Date.now()}`,
          description: 'Created via upload',
          image_url: imageUrl
        })
        analysisVersionId = version.id
        onVersionCreated?.(version)
      }

      // Create analysis with version linking
      const response = await createAnalysis({
        image_url: imageUrl,
        version_id: analysisVersionId
      })
      onAnalysisCreated(response.analysis_id)

      pollForResults(response.analysis_id)

    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Upload failed')
      setUploading(false)
    }
  }, [onAnalysisCreated, projectId, versionId, onVersionCreated])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/png': ['.png'],
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/webp': ['.webp']
    },
    maxSize: 10 * 1024 * 1024, // 10MB
    maxFiles: 1
  })

  async function pollForResults(analysisId: string) {
    const maxAttempts = 15
    let attempts = 0

    const interval = setInterval(async () => {
      attempts++

      try {
        const result = await getAnalysis(analysisId)
        
        if (result.status === 'completed') {
          clearInterval(interval)
          setUploading(false)
        } else if (result.status === 'failed' || attempts >= maxAttempts) {
          clearInterval(interval)
          setError('Analysis failed or timed out')
          setUploading(false)
        }
      } catch (err) {
        // Continue polling
      }
    }, 2000)
  }

  return (
    <div
      {...getRootProps()}
      className={`
        border-2 border-dashed rounded-lg p-12 text-center cursor-pointer
        transition-colors
        ${isDragActive ? 'border-primary bg-primary/10' : 'border-gray-300'}
        ${uploading ? 'opacity-50 cursor-not-allowed' : ''}
      `}
    >
      <input {...getInputProps()} />
      
      {uploading ? (
        <div className="space-y-2">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary mx-auto" />
          <p>Analyzing your design...</p>
        </div>
      ) : (
        <div className="space-y-2">
          <svg className="mx-auto h-12 w-12 text-gray-400" stroke="currentColor" fill="none" viewBox="0 0 48 48" aria-hidden="true">
            <path d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
          <p className="text-lg">
            {isDragActive
              ? 'Drop your screenshot here'
              : 'Drag & drop a screenshot, or click to select'}
          </p>
          <p className="text-sm text-gray-500">
            PNG, JPG, or WEBP up to 10MB
          </p>
        </div>
      )}

      {error && (
        <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded">
          <p className="text-red-600">{error}</p>
        </div>
      )}
    </div>
  )
}
