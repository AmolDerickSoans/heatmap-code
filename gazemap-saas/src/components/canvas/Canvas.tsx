'use client'

import React, { useRef, useEffect, useState, useCallback } from 'react'
import { useAppStore } from '@/lib/stores/app-store'
import { AnalysisData } from '@/types/analysis'

interface CanvasProps {
  imageUrl?: string // Optional - can be derived from analysis data
  analysisData?: AnalysisData
  className?: string
  onCanvasClick?: (x: number, y: number) => void
}

export function Canvas({ imageUrl, analysisData, className = '', onCanvasClick }: CanvasProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const containerRef = useRef<HTMLDivElement>(null)
  const [image, setImage] = useState<HTMLImageElement | null>(null)
  const [isDragging, setIsDragging] = useState(false)
  const [lastMousePos, setLastMousePos] = useState({ x: 0, y: 0 })

  const { canvas, updateCanvas } = useAppStore()

  // Load image
  useEffect(() => {
    const img = new Image()
    img.crossOrigin = 'anonymous'
    img.onload = () => {
      setImage(img)
    }

    // Priority: provided imageUrl > analysis original image > heatmap as fallback
    const imageSrc = imageUrl ||
                    (analysisData ? `/api/placeholder/original/${analysisData.analysis_id}` : undefined) ||
                    analysisData?.heatmap_url

    if (imageSrc) {
      img.src = imageSrc
    }
  }, [imageUrl, analysisData])

  // Handle canvas resize and redraw
  const redrawCanvas = useCallback(() => {
    const canvas = canvasRef.current
    const container = containerRef.current
    if (!canvas || !container || !image) return

    const ctx = canvas.getContext('2d')
    if (!ctx) return

    // Set canvas size to container size
    const rect = container.getBoundingClientRect()
    canvas.width = rect.width
    canvas.height = rect.height

    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height)

    // Save context for transformations
    ctx.save()

    // Apply transformations
    ctx.translate(canvas.width / 2 + canvas.panX, canvas.height / 2 + canvas.panY)
    ctx.scale(canvas.zoom, canvas.zoom)
    ctx.translate(-image.width / 2, -image.height / 2)

    // Draw image
    ctx.drawImage(image, 0, 0)

    // Draw heatmap overlay if available and enabled
    if (analysisData?.heatmap_url && canvas.showHeatmap && canvas.heatmapOpacity > 0) {
      const heatmapImg = new Image()
      heatmapImg.crossOrigin = 'anonymous'
      heatmapImg.onload = () => {
        ctx.save()
        ctx.globalAlpha = canvas.heatmapOpacity
        ctx.drawImage(heatmapImg, 0, 0, image.width, image.height)
        ctx.globalAlpha = 1.0
        ctx.restore()

        // Draw analysis overlays on top of heatmap
        if (analysisData) {
          drawAnalysisOverlays(ctx, analysisData, image.width, image.height)
        }
      }
      heatmapImg.src = analysisData.heatmap_url
    } else if (analysisData) {
      // Draw analysis overlays without heatmap
      drawAnalysisOverlays(ctx, analysisData, image.width, image.height)
    }

    ctx.restore()
  }, [image, canvas, analysisData])

  // Draw analysis overlays (elements, focal points, etc.)
  const drawAnalysisOverlays = (
    ctx: CanvasRenderingContext2D,
    data: AnalysisData,
    imgWidth: number,
    imgHeight: number
  ) => {
    // Draw element bounding boxes
    if (canvas.showElements && data.element_scores) {
      data.element_scores.forEach(elem => {
        if (!elem.bounding_box || elem.bounding_box.length < 4) return

        const [x1, y1, x2, y2] = elem.bounding_box

        // Color based on attention score
        const score = elem.attention_score
        const color = score > 70 ? 'rgba(0, 255, 0, 0.8)' :
                      score > 40 ? 'rgba(255, 255, 0, 0.8)' :
                      'rgba(255, 0, 0, 0.8)'

        ctx.strokeStyle = color
        ctx.lineWidth = 2 / canvas.zoom // Adjust line width for zoom
        ctx.strokeRect(x1, y1, x2 - x1, y2 - y1)

        // Draw label
        ctx.fillStyle = color
        ctx.fillRect(x1, y1 - 20 / canvas.zoom, 60 / canvas.zoom, 20 / canvas.zoom)
        ctx.fillStyle = 'black'
        ctx.font = `${12 / canvas.zoom}px sans-serif`
        ctx.fillText(`${score}%`, x1 + 5 / canvas.zoom, y1 - 6 / canvas.zoom)
      })
    }

    // Draw focal points
    if (canvas.showFocalPoints && data.focal_points) {
      data.focal_points.forEach((point, index) => {
        const [x, y] = point

        // Draw numbered circle
        ctx.fillStyle = 'rgba(255, 0, 0, 0.8)'
        ctx.beginPath()
        ctx.arc(x, y, 15 / canvas.zoom, 0, 2 * Math.PI)
        ctx.fill()

        ctx.fillStyle = 'white'
        ctx.font = `bold ${14 / canvas.zoom}px sans-serif`
        ctx.textAlign = 'center'
        ctx.textBaseline = 'middle'
        ctx.fillText((index + 1).toString(), x, y)
      })
    }

    // Draw scan path
    if (canvas.showScanPath && data.scan_path && data.scan_path.length > 1) {
      ctx.strokeStyle = 'rgba(0, 123, 255, 0.8)'
      ctx.lineWidth = 3 / canvas.zoom
      ctx.beginPath()

      data.scan_path.forEach((point, index) => {
        const [x, y] = point
        if (index === 0) {
          ctx.moveTo(x, y)
        } else {
          ctx.lineTo(x, y)
        }
      })

      ctx.stroke()

      // Draw direction arrows
      data.scan_path.forEach((point, index) => {
        if (index < data.scan_path.length - 1) {
          const [x1, y1] = point
          const [x2, y2] = data.scan_path[index + 1]

          // Draw arrowhead
          const angle = Math.atan2(y2 - y1, x2 - x1)
          const arrowLength = 10 / canvas.zoom

          ctx.beginPath()
          ctx.moveTo(x2, y2)
          ctx.lineTo(
            x2 - arrowLength * Math.cos(angle - Math.PI / 6),
            y2 - arrowLength * Math.sin(angle - Math.PI / 6)
          )
          ctx.moveTo(x2, y2)
          ctx.lineTo(
            x2 - arrowLength * Math.cos(angle + Math.PI / 6),
            y2 - arrowLength * Math.sin(angle + Math.PI / 6)
          )
          ctx.stroke()
        }
      })
    }
  }

  // Redraw when dependencies change
  useEffect(() => {
    redrawCanvas()
  }, [redrawCanvas])

  // Handle mouse events
  const handleMouseDown = (e: React.MouseEvent) => {
    if (canvas.tool === 'pan') {
      setIsDragging(true)
      setLastMousePos({ x: e.clientX, y: e.clientY })
    }
  }

  const handleMouseMove = (e: React.MouseEvent) => {
    if (isDragging && canvas.tool === 'pan') {
      const deltaX = e.clientX - lastMousePos.x
      const deltaY = e.clientY - lastMousePos.y

      updateCanvas({
        panX: canvas.panX + deltaX,
        panY: canvas.panY + deltaY
      })

      setLastMousePos({ x: e.clientX, y: e.clientY })
    }
  }

  const handleMouseUp = () => {
    setIsDragging(false)
  }

  const handleWheel = (e: React.WheelEvent) => {
    e.preventDefault()
    const zoomFactor = e.deltaY > 0 ? 0.9 : 1.1
    const newZoom = Math.max(0.1, Math.min(5, canvas.zoom * zoomFactor))
    updateCanvas({ zoom: newZoom })
  }

  const handleClick = (e: React.MouseEvent) => {
    if (canvas.tool === 'comment' && onCanvasClick && image) {
      const rect = canvasRef.current?.getBoundingClientRect()
      if (rect) {
        // Get mouse position relative to canvas
        const mouseX = e.clientX - rect.left
        const mouseY = e.clientY - rect.top

        // Reverse the transformation to get image coordinates
        const canvasCenterX = rect.width / 2
        const canvasCenterY = rect.height / 2

        // Account for pan and zoom
        const imageX = (mouseX - canvasCenterX - canvas.panX) / canvas.zoom + image.width / 2
        const imageY = (mouseY - canvasCenterY - canvas.panY) / canvas.zoom + image.height / 2

        // Ensure coordinates are within image bounds
        const clampedX = Math.max(0, Math.min(image.width, imageX))
        const clampedY = Math.max(0, Math.min(image.height, imageY))

        onCanvasClick(clampedX, clampedY)
      }
    }
  }

  return (
    <div
      ref={containerRef}
      className={`relative overflow-hidden bg-gray-100 ${className}`}
      style={{ cursor: canvas.tool === 'pan' ? 'grab' : canvas.tool === 'comment' ? 'crosshair' : 'default' }}
    >
      <canvas
        ref={canvasRef}
        className="w-full h-full"
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseUp}
        onWheel={handleWheel}
        onClick={handleClick}
      />

      {/* Canvas controls overlay */}
      <div className="absolute top-4 left-4 bg-white/90 backdrop-blur rounded-lg p-2 shadow-lg">
        <div className="flex items-center gap-2 text-sm">
          <span>Zoom: {(canvas.zoom * 100).toFixed(0)}%</span>
          <button
            onClick={() => updateCanvas({ zoom: Math.max(0.1, canvas.zoom - 0.1) })}
            className="px-2 py-1 bg-gray-200 rounded hover:bg-gray-300"
          >
            -
          </button>
          <button
            onClick={() => updateCanvas({ zoom: Math.min(5, canvas.zoom + 0.1) })}
            className="px-2 py-1 bg-gray-200 rounded hover:bg-gray-300"
          >
            +
          </button>
          <button
            onClick={() => updateCanvas({ panX: 0, panY: 0, zoom: 1 })}
            className="px-2 py-1 bg-gray-200 rounded hover:bg-gray-300"
          >
            Reset
          </button>
        </div>
      </div>

      {/* Layer controls */}
      <div className="absolute top-4 right-4 bg-white/90 backdrop-blur rounded-lg p-3 shadow-lg">
        <div className="flex flex-col gap-3 text-sm">
          <div>
            <label className="block text-xs font-medium mb-1">Heatmap Opacity</label>
            <input
              type="range"
              min="0"
              max="1"
              step="0.1"
              value={canvas.heatmapOpacity}
              onChange={(e) => updateCanvas({ heatmapOpacity: parseFloat(e.target.value) })}
              className="w-full"
            />
            <span className="text-xs text-gray-600">{Math.round(canvas.heatmapOpacity * 100)}%</span>
          </div>

          <div className="border-t pt-2">
            <label className="flex items-center gap-2">
              <input
                type="checkbox"
                checked={canvas.showElements}
                onChange={(e) => updateCanvas({ showElements: e.target.checked })}
              />
              Elements
            </label>
            <label className="flex items-center gap-2">
              <input
                type="checkbox"
                checked={canvas.showFocalPoints}
                onChange={(e) => updateCanvas({ showFocalPoints: e.target.checked })}
              />
              Focal Points
            </label>
            <label className="flex items-center gap-2">
              <input
                type="checkbox"
                checked={canvas.showScanPath}
                onChange={(e) => updateCanvas({ showScanPath: e.target.checked })}
              />
              Scan Path
            </label>
          </div>
        </div>
      </div>
    </div>
  )
}