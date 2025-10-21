'use client'

import { useEffect, useRef, useState } from 'react'
import { AnalysisData } from '@/types/analysis'

interface HeatmapViewerProps {
  data: AnalysisData
}

export function HeatmapViewer({ data }: HeatmapViewerProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const [opacity, setOpacity] = useState(0.7)
  const [showElements, setShowElements] = useState(true)
  const [showFocalPoints, setShowFocalPoints] = useState(true)

  useEffect(() => {
    if (!canvasRef.current) return

    const canvas = canvasRef.current
    const ctx = canvas.getContext('2d')
    if (!ctx) return

    // Load original image
    const originalImg = new Image()
    originalImg.src = data.original_image_url
    
    originalImg.onload = () => {
      canvas.width = originalImg.width
      canvas.height = originalImg.height

      // Draw original image
      ctx.drawImage(originalImg, 0, 0)

      // Load and overlay heatmap
      const heatmapImg = new Image()
      heatmapImg.src = data.heatmap_url
      
      heatmapImg.onload = () => {
        ctx.globalAlpha = opacity
        ctx.drawImage(heatmapImg, 0, 0)
        ctx.globalAlpha = 1.0

        // Draw element bounding boxes
        if (showElements) {
          drawElements(ctx, data.element_scores, canvas.width, canvas.height)
        }

        // Draw focal points
        if (showFocalPoints) {
          drawFocalPoints(ctx, data.focal_points)
        }
      }
    }
  }, [data, opacity, showElements, showFocalPoints])

  function drawElements(
    ctx: CanvasRenderingContext2D,
    elements: AnalysisData['element_scores'],
    width: number,
    height: number
  ) {
    elements.forEach(elem => {
      if (!elem.bounding_box || elem.bounding_box.length < 4) return

      const [x1, y1, x2, y2] = elem.bounding_box

      // Color based on attention score
      const score = elem.attention_score
      const color = score > 70 ? 'rgba(0, 255, 0, 0.8)' :
                    score > 40 ? 'rgba(255, 255, 0, 0.8)' :
                    'rgba(255, 0, 0, 0.8)'

      ctx.strokeStyle = color
      ctx.lineWidth = 2
      ctx.strokeRect(x1, y1, x2 - x1, y2 - y1)

      // Draw label
      ctx.fillStyle = color
      ctx.fillRect(x1, y1 - 20, 60, 20)
      ctx.fillStyle = 'black'
      ctx.font = '12px sans-serif'
      ctx.fillText(`${score}%`, x1 + 5, y1 - 6)
    })
  }

  function drawFocalPoints(ctx: CanvasRenderingContext2D, points: Array<[number, number]>) {
    points.forEach((point, index) => {
      const [y, x] = point

      // Draw numbered circle
      ctx.fillStyle = 'rgba(255, 0, 0, 0.8)'
      ctx.beginPath()
      ctx.arc(x, y, 15, 0, 2 * Math.PI)
      ctx.fill()

      ctx.fillStyle = 'white'
      ctx.font = 'bold 14px sans-serif'
      ctx.textAlign = 'center'
      ctx.textBaseline = 'middle'
      ctx.fillText((index + 1).toString(), x, y)
    })
  }

  return (
    <div className="space-y-4">
      <div className="bg-white rounded-lg shadow p-4">
        <canvas
          ref={canvasRef}
          className="max-w-full h-auto border border-gray-200 rounded"
        />
      </div>

      <div className="bg-white rounded-lg shadow p-4 space-y-4">
        <div>
          <label className="block text-sm font-medium mb-2">
            Heatmap Opacity: {Math.round(opacity * 100)}%
          </label>
          <input
            type="range"
            min="0"
            max="1"
            step="0.1"
            value={opacity}
            onChange={(e) => setOpacity(parseFloat(e.target.value))}
            className="w-full"
          />
        </div>

        <div className="flex gap-4">
          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              checked={showElements}
              onChange={(e) => setShowElements(e.target.checked)}
            />
            <span>Show Element Boxes</span>
          </label>

          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              checked={showFocalPoints}
              onChange={(e) => setShowFocalPoints(e.target.checked)}
            />
            <span>Show Focal Points</span>
          </label>
        </div>

        <button
          onClick={() => {/* Download functionality */}}
          className="w-full bg-primary text-primary-foreground py-2 rounded hover:bg-primary/90"
        >
          Download Heatmap
        </button>
      </div>
    </div>
  )
}
