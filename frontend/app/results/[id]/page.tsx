'use client'

import { useEffect, useState } from 'react'
import { useParams, useRouter } from 'next/navigation'

interface Analysis {
  id: string
  module: string
  result: any
  confidence: number
  created_at: string
}

interface Score {
  problem_solution_fit: number
  market_potential: number
  competition: number
  technical_feasibility: number
  financial_viability: number
  overall_score: number
  rationale: string
}

export default function Results() {
  const params = useParams()
  const router = useRouter()
  const [loading, setLoading] = useState(false)
  const [analysis, setAnalysis] = useState<Analysis | null>(null)
  const [score, setScore] = useState<Score | null>(null)

  const ideaId = params.id as string

  useEffect(() => {
    async function loadAnalysis() {
      if (!ideaId) return

      try {
        setLoading(true)
        const response = await fetch(`http://localhost:8000/api/ideas/${ideaId}`)
        if (!response.ok) {
          throw new Error('Failed to load idea')
        }
        const ideaData = await response.json()

        // Load analysis
        const analysisResponse = await fetch(`http://localhost:8000/api/analyses/${ideaId}`)
        if (!analysisResponse.ok) {
          throw new Error('Failed to load analysis')
        }
        const analysisData = await analysisResponse.json()

        setAnalysis(analysisData)
        setScore(analysisData.score)
      } catch (error) {
        console.error('Error loading analysis:', error)
      } finally {
        setLoading(false)
      }
    }

    loadAnalysis()
  }, [ideaId])

  if (loading && !analysis) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-slate-200 border-t-blue-600"></div>
      </div>
    )
  }

  if (!analysis) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-50 via-slate-100 to-slate-200">
        <div className="container mx-auto px-4 py-8">
          <Link href="/" className="text-slate-400 hover:text-slate-300 mb-6">
            ← Back to Dashboard
          </Link>

          <div className="bg-white/10 backdrop-blur-sm rounded-lg p-6">
            <div className="animate-pulse flex items-center justify-center">
              <div className="h-12 w-12 border-4 border-blue-600 border-t-transparent rounded-full"></div>
            </div>
          </div>
        </div>
      </div>
    )
  }

  const getScoreColor = (score: number, max: number = 10) => {
    if (score >= max * 0.8) return 'text-green-600'
    if (score >= max * 0.6) return 'text-green-500'
    if (score >= max * 0.4) return 'text-yellow-500'
    return 'text-red-600'
  }

  const getScoreLabel = (score: number, max: number = 10) => {
    if (score >= max * 0.8) return 'Excellent'
    if (score >= max * 0.6) return 'Good'
    if (score >= max * 0.4) return 'Fair'
    return 'Needs Improvement'
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-slate-100 to-slate-200">
      <div className="container mx-auto px-4 py-8">
        <Link href="/" className="text-slate-400 hover:text-slate-300 mb-6">
          ← Back to Dashboard
        </Link>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* Analysis Modules */}
          <div className="md:col-span-2">
            <h2 className="text-3xl font-bold text-white mb-6">
              Analysis Results
            </h2>

            {analysis?.analyses?.map((analysis: Analysis, index: number) => (
              <div key={analysis.id} className="bg-white/10 backdrop-blur-sm rounded-lg p-6 shadow-lg">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="text-xl font-semibold text-slate-800">
                    {analysis.module.replace('_', ' ').replace(/\b\w/g, ' ')}
                  </h3>
                  <span className={`text-sm font-medium ${getScoreColor(analysis.confidence, 10)}`}>
                    {analysis.confidence.toFixed(2)} confidence
                  </span>
                </div>

                <div className="text-slate-700 space-y-4">
                  <div className="bg-slate-50 rounded-lg p-4">
                    <h4 className="text-lg font-semibold mb-2">
                      Result
                    </h4>
                    <pre className="whitespace-pre-wrap text-sm text-slate-600 overflow-x-auto">
                      {JSON.stringify(analysis.result, null, 2)}
                    </pre>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {/* Overall Score Card */}
          {score && (
            <div className="md:col-span-1">
              <div className="bg-white/10 backdrop-blur-sm rounded-lg p-6 shadow-lg">
                <h2 className="text-2xl font-bold text-white mb-4">
                  Overall Score
                </h2>

                <div className="text-6xl font-bold text-center py-8">
                  <div className={`inline-block ${getScoreColor(score.overall_score, 10)}`}>
                    {score.overall_score.toFixed(1)}
                  </div>
                  <div className="text-center">
                    <div className={`text-lg font-semibold ${getScoreColor(score.overall_score, 10)}`}>
                      {getScoreLabel(score.overall_score, 10)}
                    </div>
                    <div className="text-sm text-slate-600 mt-2">
                      out of 10
                    </div>
                  </div>
                </div>

                <div className="mt-6 space-y-4">
                  <div>
                    <span className="text-slate-600 font-medium">Problem-Solution Fit:</span>
                    <div className="flex items-center">
                      <div className={`flex-1 h-3 bg-slate-200 rounded ${getScoreColor(score.problem_solution_fit, 10)}`}>
                        {score.problem_solution_fit.toFixed(1)}
                      </div>
                      <span className="ml-2 text-slate-600 text-sm">/ 10</span>
                    </div>
                  </div>

                  <div>
                    <span className="text-slate-600 font-medium">Market Potential:</span>
                    <div className="flex items-center">
                      <div className={`flex-1 h-3 bg-slate-200 rounded ${getScoreColor(score.market_potential, 10)}`}>
                        {score.market_potential.toFixed(1)}
                      </div>
                      <span className="ml-2 text-slate-600 text-sm">/ 10</span>
                    </div>
                  </div>

                  <div>
                    <span className="text-slate-600 font-medium">Competition:</span>
                    <div className="flex items-center">
                      <div className={`flex-1 h-3 bg-slate-200 rounded ${getScoreColor(score.competition, 10)}`}>
                        {score.competition.toFixed(1)}
                      </div>
                      <span className="ml-2 text-slate-600 text-sm">/ 10</span>
                    </div>
                  </div>

                  <div>
                    <span className="text-slate-600 font-medium">Technical Feasibility:</span>
                    <div className="flex items-center">
                      <div className={`flex-1 h-3 bg-slate-200 rounded ${getScoreColor(score.technical_feasibility, 10)}`}>
                        {score.technical_feasibility.toFixed(1)}
                      </div>
                      <span className="ml-2 text-slate-600 text-sm">/ 10</span>
                    </div>
                  </div>

                  <div>
                    <span className="text-slate-600 font-medium">Financial Viability:</span>
                    <div className="flex items-center">
                      <div className={`flex-1 h-3 bg-slate-200 rounded ${getScoreColor(score.financial_viability, 10)}`}>
                        {score.financial_viability.toFixed(1)}
                      </div>
                      <span className="ml-2 text-slate-600 text-sm">/ 10</span>
                    </div>
                  </div>

                  {score.rationale && (
                    <div className="mt-6">
                      <h3 className="text-lg font-semibold mb-2">
                        Rationale
                      </h3>
                      <p className="text-slate-700 text-sm whitespace-pre-wrap">
                        {score.rationale}
                      </p>
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* Actions */}
          <div className="col-span-1 md:col-span-3">
            <div className="bg-white/10 backdrop-blur-sm rounded-lg p-6">
              <h3 className="text-xl font-semibold text-white mb-4">
                Actions
              </h3>

              <button
                onClick={() => router.push(`/upload`)}
                className="w-full bg-slate-800 text-white px-6 py-3 rounded-lg font-semibold hover:bg-slate-700 transition-all duration-200"
              >
                Upload New Idea
              </button>

              <button
                onClick={() => router.push(`/results/${ideaId}/edit`)}
                className="w-full bg-blue-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-blue-700 transition-all duration-200"
              >
                Refine Analysis
              </button>

              <button
                onClick={() => {
                  if (window.confirm('Are you sure you want to delete this idea?')) {
                    fetch(`http://localhost:8000/api/ideas/${ideaId}`, { method: 'DELETE' })
                      .then(() => router.push('/'))
                  }
                }}
                className="w-full bg-red-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-red-700 transition-all duration-200"
              >
                Delete Idea
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
