'use client'

import { AnalysisData } from '@/types/analysis'

interface AnalysisResultsProps {
  data: AnalysisData
}

export function AnalysisResults({ data }: AnalysisResultsProps) {
  return (
    <div className="bg-white rounded-lg shadow p-4 space-y-4">
      <h2 className="text-2xl font-bold">Analysis Results</h2>
      <div className="grid grid-cols-3 gap-4 text-center">
        <div>
          <p className="text-sm text-gray-500">Avg. Attention</p>
          <p className="text-2xl font-bold">{(data.metrics.average_attention * 100).toFixed(1)}%</p>
        </div>
        <div>
          <p className="text-sm text-gray-500">Dispersion</p>
          <p className="text-2xl font-bold">{data.metrics.attention_dispersion.toFixed(2)}</p>
        </div>
        <div>
          <p className="text-sm text-gray-500">Above Fold</p>
          <p className="text-2xl font-bold">{(data.metrics.above_fold_attention * 100).toFixed(1)}%</p>
        </div>
      </div>
      <div>
        <h3 className="text-lg font-bold">Element Scores</h3>
        <ul className="space-y-2 mt-2">
          {data.element_scores.map((element, index) => (
            <li key={element.id || index} className="flex justify-between items-center p-2 rounded-lg bg-gray-50">
              <div className="flex-1">
                <span className="font-medium">{element.type}</span>
                <span className="text-gray-600 ml-2">{element.description}</span>
                {element.is_interactive && (
                  <span className="ml-2 px-2 py-1 text-xs bg-blue-100 text-blue-800 rounded">Interactive</span>
                )}
              </div>
              <div className="text-right">
                <span className="font-bold">{element.attention_score}%</span>
                <div className="text-xs text-gray-500">
                  Importance: {element.importance_score}/100
                </div>
              </div>
            </li>
          ))}
        </ul>
      </div>
    </div>
  )
}
