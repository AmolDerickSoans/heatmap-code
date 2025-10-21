'use client'

import React, { useRef, useEffect, useState } from 'react'
import h337 from 'heatmap.js'

interface HeatmapDataPoint {
  x: number
  y: number
  value: number
}

interface HeatmapComponentProps {
  dataPoints: HeatmapDataPoint[]
}

const HeatmapComponent: React.FC<HeatmapComponentProps> = ({ dataPoints }) => {
  const heatmapRef = useRef<HTMLDivElement>(null)
  const [heatmapInstance, setHeatmapInstance] = useState<h337.Heatmap<'value', 'x', 'y'> | null>(null)

  useEffect(() => {
    if (heatmapRef.current && !heatmapInstance) {
      const instance = h337.create({
        container: heatmapRef.current,
      })
      setHeatmapInstance(instance)
    }

    return () => {
      if (heatmapInstance) {
        // A more robust way to cleanup
        if (heatmapRef.current) {
          heatmapRef.current.innerHTML = ''
        }
      }
    }
  }, [heatmapInstance])

  useEffect(() => {
    if (heatmapInstance && dataPoints) {
      const max = Math.max(...dataPoints.map((p) => p.value), 0)
      heatmapInstance.setData({
        max: max,
        data: dataPoints,
      })
    }
  }, [heatmapInstance, dataPoints])

  return (
    <div
      ref={heatmapRef}
      style={{ width: '100%', height: '500px' }}
    />
  )
}

export default HeatmapComponent
