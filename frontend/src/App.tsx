import React from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { DashboardLayout } from './components/layout/DashboardLayout'
import { LandingPage } from './pages/LandingPage'
import { ResumeUploadPage } from './pages/ResumeUploadPage'
import { ResumeAnalysisPage } from './pages/ResumeAnalysisPage'
import { DashboardOverviewPage } from './pages/DashboardOverviewPage'
import { JobRecommendationsPage } from './pages/JobRecommendationsPage'
import { ExploreJobsPage } from './pages/ExploreJobsPage'
import { JobDetailPage } from './pages/JobDetailPage'
import { SkillAnalysisPage } from './pages/SkillAnalysisPage'
import { AgentPage } from './pages/AgentPage'
import { useCandidate } from './hooks/useCandidate'

function App() {
  const { candidateId, setCandidateId } = useCandidate()

  return (
    <BrowserRouter>
      <Routes>
        {/* Landing */}
        <Route path="/" element={<LandingPage />} />

        {/* Resume upload (outside dashboard layout) */}
        <Route
          path="/resume/upload"
          element={
            <div className="min-h-screen bg-gray-50">
              <div className="max-w-4xl mx-auto">
                <div className="p-4 border-b border-gray-200 bg-white flex items-center gap-2">
                  <a href="/" className="text-sm font-bold text-gray-900">MiniHire AI</a>
                  <span className="text-gray-400">/</span>
                  <span className="text-sm text-gray-600">Upload Resume</span>
                </div>
              </div>
              <ResumeUploadPage onCandidateCreated={setCandidateId} />
            </div>
          }
        />

        {/* Dashboard app */}
        <Route element={<DashboardLayout />}>
          <Route path="/dashboard" element={<DashboardOverviewPage candidateId={candidateId} />} />
          <Route path="/resume/analysis" element={<ResumeAnalysisPage candidateId={candidateId} />} />
          <Route path="/recommendations" element={<JobRecommendationsPage candidateId={candidateId} />} />
          <Route path="/jobs" element={<ExploreJobsPage candidateId={candidateId} />} />
          <Route path="/jobs/:jobId" element={<JobDetailPage />} />
          <Route path="/skills" element={<SkillAnalysisPage candidateId={candidateId} />} />
          <Route path="/history" element={<DashboardOverviewPage candidateId={candidateId} />} />
          <Route path="/agent" element={<AgentPage candidateId={candidateId} />} />
          <Route path="/settings" element={<SettingsPage candidateId={candidateId} onClear={() => setCandidateId(null)} />} />
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}

function SettingsPage({ candidateId, onClear }: { candidateId: number | null; onClear: () => void }) {
  return (
    <div className="p-8 max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Settings</h1>
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <h2 className="font-semibold text-gray-800 mb-2">Session</h2>
        <p className="text-sm text-gray-600 mb-4">
          Current candidate ID: <code className="bg-gray-100 px-1 rounded">{candidateId ?? 'None'}</code>
        </p>
        {candidateId && (
          <button
            onClick={onClear}
            className="px-4 py-2 text-sm bg-red-50 text-red-700 border border-red-200 rounded-lg hover:bg-red-100 transition-colors"
          >
            Clear session (upload new resume)
          </button>
        )}
        {!candidateId && (
          <a href="/resume/upload" className="inline-flex items-center gap-2 px-4 py-2 text-sm bg-navy-700 text-white rounded-lg hover:bg-navy-800 transition-colors">
            Upload Resume
          </a>
        )}
      </div>
      <div className="mt-4 bg-yellow-50 border border-yellow-200 rounded-xl p-4">
        <p className="text-sm text-yellow-800">
          <strong>Note:</strong> Job data is demo/fictional data for demonstration purposes.
          Match scores are estimates based on semantic similarity and skill overlap.
          They are not hiring predictions.
        </p>
      </div>
    </div>
  )
}

export default App
