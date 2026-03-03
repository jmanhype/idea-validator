'use client'

import { useState } from 'react'

interface Idea {
  title: string
  problem: string
  solution: string
  targetMarket: string
  assumptions: string
  revenueModel: string
  competitiveLandscape: string
}

export default function Upload() {
  const [loading, setLoading] = useState(false)
  const [idea, setIdea] = useState<Partial<Idea>>({})

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault()
    setLoading(true)

    const formData = new FormData(e.currentTarget)

    const ideaData: Idea = {
      title: formData.get('title') as string,
      problem: formData.get('problem') as string,
      solution: formData.get('solution') as string,
      targetMarket: formData.get('targetMarket') as string,
      assumptions: formData.get('assumptions') as string,
      revenueModel: formData.get('revenueModel') as string,
      competitiveLandscape: formData.get('competitiveLandscape') as string,
    }

    try {
      const response = await fetch('http://localhost:8000/api/ideas', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(ideaData),
      })

      if (!response.ok) {
        throw new Error('Failed to upload idea')
      }

      const data = await response.json()
      setIdea(data)
      setLoading(false)

      // Redirect to results page
      window.location.href = `/results/${data.id}`
    } catch (error) {
      console.error('Error uploading idea:', error)
      setLoading(false)
      alert('Failed to upload idea. Please try again.')
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-slate-100 to-slate-200">
      <div className="container mx-auto px-4 py-8">
        <Link href="/" className="text-slate-400 hover:text-slate-300 mb-6">
          ← Back to Dashboard
        </Link>

        <div className="max-w-2xl mx-auto">
          <h1 className="text-4xl font-bold text-white mb-8">
            Upload Your Idea
          </h1>
          <p className="text-slate-300 text-lg mb-8">
            Submit your business idea for validation
          </p>

          <form onSubmit={handleSubmit} className="bg-white/10 backdrop-blur-sm rounded-lg p-8 shadow-xl">
            <div className="space-y-6">
              <div>
                <label htmlFor="title" className="block text-sm font-medium text-slate-700 mb-2">
                  Title *
                </label>
                <input
                  type="text"
                  id="title"
                  name="title"
                  required
                  className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  placeholder="Your business idea title"
                />
              </div>

              <div>
                <label htmlFor="problem" className="block text-sm font-medium text-slate-700 mb-2">
                  Problem Statement *
                </label>
                <textarea
                  id="problem"
                  name="problem"
                  required
                  rows={3}
                  className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  placeholder="What problem does your idea solve?"
                />
              </div>

              <div>
                <label htmlFor="solution" className="block text-sm font-medium text-slate-700 mb-2">
                  Solution Overview *
                </label>
                <textarea
                  id="solution"
                  name="solution"
                  required
                  rows={3}
                  className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  placeholder="How does your idea solve this problem?"
                />
              </div>

              <div>
                <label htmlFor="targetMarket" className="block text-sm font-medium text-slate-700 mb-2">
                  Target Market *
                </label>
                <input
                  type="text"
                  id="targetMarket"
                  name="targetMarket"
                  required
                  className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  placeholder="Who are your target customers?"
                />
              </div>

              <div>
                <label htmlFor="assumptions" className="block text-sm font-medium text-slate-700 mb-2">
                  Key Assumptions
                </label>
                <textarea
                  id="assumptions"
                  name="assumptions"
                  rows={4}
                  className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  placeholder="What assumptions are you making? (one per line)"
                />
              </div>

              <div>
                <label htmlFor="revenueModel" className="block text-sm font-medium text-slate-700 mb-2">
                  Revenue Model
                </label>
                <input
                  type="text"
                  id="revenueModel"
                  name="revenueModel"
                  className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  placeholder="e.g., Subscription $29/mo, Per-transaction, Freemium"
                />
              </div>

              <div>
                <label htmlFor="competitiveLandscape" className="block text-sm font-medium text-slate-700 mb-2">
                  Competitive Landscape
                </label>
                <textarea
                  id="competitiveLandscape"
                  name="competitiveLandscape"
                  rows={3}
                  className="w-full px-4 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
                  placeholder="Who are your competitors?"
                />
              </div>
            </div>

            <div className="flex justify-end">
              <button
                type="submit"
                disabled={loading}
                className="bg-blue-600 text-white px-8 py-3 rounded-lg font-semibold hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all duration-200"
              >
                {loading ? 'Analyzing...' : 'Upload & Validate'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  )
}
