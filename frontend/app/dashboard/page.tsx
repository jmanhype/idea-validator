'use client'

import Link from 'next/link'

export default function Dashboard() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-slate-100 to-slate-200">
      <div className="container mx-auto px-4 py-8">
        <h1 className="text-4xl font-bold text-white mb-8">
          Idea Validator
        </h1>
        <p className="text-slate-300 text-lg mb-8">
          Simple, fast business idea validation platform
        </p>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-12">
          <Link
            href="/upload"
            className="bg-white/10 backdrop-blur-sm rounded-lg p-6 hover:bg-white/20 transition-all duration-200"
          >
            <div className="text-2xl font-semibold mb-2">
              🚀 Upload New Idea
            </div>
            <p className="text-slate-600">
              Submit your business idea for validation
            </p>
          </Link>
          <div className="bg-white/10 backdrop-blur-sm rounded-lg p-6">
            <h2 className="text-xl font-semibold mb-4">
              Recent Ideas
            </h2>
            <div className="space-y-4">
              <div className="border-b border-slate-200 rounded-lg p-4 hover:bg-slate-50 transition-all duration-200">
                <h3 className="font-semibold text-slate-800 mb-2">
                  No ideas yet
                </h3>
                <p className="text-slate-600">
                  Upload your first idea to get started
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
