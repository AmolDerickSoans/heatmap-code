figma.showUI(__html__, { width: 400, height: 600 })

figma.ui.onmessage = async (msg) => {
  if (msg.type === 'analyze-selection') {
    await analyzeSelection()
  } else if (msg.type === 'apply-heatmap') {
    await applyHeatmap(msg.heatmapUrl, msg.analysisData)
  }
}

async function analyzeSelection() {
  const selection = figma.currentPage.selection

  if (selection.length === 0) {
    figma.ui.postMessage({
      type: 'error',
      message: 'Please select a frame to analyze'
    })
    return
  }

  const node = selection[0]

  if (node.type !== 'FRAME' && node.type !== 'COMPONENT') {
    figma.ui.postMessage({
      type: 'error',
      message: 'Please select a frame or component'
    })
    return
  }

  // Export frame as PNG
  figma.ui.postMessage({ type: 'status', message: 'Exporting frame...' })
  
  const imageBytes = await node.exportAsync({
    format: 'PNG',
    constraint: { type: 'SCALE', value: 2 }
  })

  // Send to backend
  figma.ui.postMessage({
    type: 'image-ready',
    imageBytes: Array.from(imageBytes),
    width: node.width,
    height: node.height
  })
}

async function applyHeatmap(heatmapUrl: string, analysisData: any) {
  // Create new frame for heatmap overlay
  const heatmapFrame = figma.createFrame()
  heatmapFrame.name = 'GazeMap Heatmap'
  heatmapFrame.resize(analysisData.width, analysisData.height)

  // Load heatmap image
  const image = await loadImage(heatmapUrl)
  heatmapFrame.fills = [{
    type: 'IMAGE',
    imageHash: image.hash,
    scaleMode: 'FILL',
    opacity: 0.7
  }]

  // Add focal point markers
  analysisData.focal_points.forEach((point: [number, number], index: number) => {
    const marker = figma.createEllipse()
    marker.resize(30, 30)
    marker.x = point[1] - 15
    marker.y = point[0] - 15
    marker.fills = [{ type: 'SOLID', color: { r: 1, g: 0, b: 0 }, opacity: 0.8 }]
    
    // Add number label
    const text = figma.createText()
    text.characters = (index + 1).toString()
    text.fontSize = 16
    text.fontName = { family: 'Inter', style: 'Bold' }
    text.fills = [{ type: 'SOLID', color: { r: 1, g: 1, b: 1 } }]
    text.x = point[1] - 5
    text.y = point[0] - 8

    heatmapFrame.appendChild(marker)
    heatmapFrame.appendChild(text)
  })

  figma.ui.postMessage({
    type: 'success',
    message: 'Heatmap applied successfully!'
  })
}

async function loadImage(url: string): Promise<any> {
  // Fetch image and create Figma image
  const response = await fetch(url)
  const imageBytes = new Uint8Array(await response.arrayBuffer())
  return figma.createImage(imageBytes)
}
