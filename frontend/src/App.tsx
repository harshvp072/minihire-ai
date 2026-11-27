import React from 'react'
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './contexts/AuthContext'
import { DashboardLayout } from './components/layout/DashboardLayout'
import { ProtectedRoute } from './components/layout/ProtectedRoute'

import { LandingPage } from './pages/LandingPage'
import { LoginPage } from './pages/LoginPage'
import { RegisterPage } from './pages/RegisterPage'
import { ResumeUploadPage } from './pages/ResumeUploadPage'
import { ResumeAnalysisPage } from './pages/ResumeAnalysisPage'
import { DashboardOverviewPage } from './pages/DashboardOverviewPage'
import { JobRecommendationsPage } from './pages/JobRecommendationsPage'
import { ExploreJobsPage } from './pages/ExploreJobsPage'
import { JobDetailPage } from './pages/JobDetailPage'
import { SkillAnalysisPage } from './pages/SkillAnalysisPage'
import { AgentPage } from './pages/AgentPage'

function AppRoutes() {
  const { candidateId, setCandidateId, signOut, user } = useAuth()

  return (
    <Routes>
      {/* Public */}
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      {/* Resume upload — protected but outside dashboard layout */}
      <Route
        path="/resume/upload"
        element={
          <ProtectedRoute>
            <div className="min-h-screen bg-gray-50">
              <div className="max-w-4xl mx-auto">
                <div className="p-4 border-b border-gray-200 bg-white flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <a href="/" className="text-sm font-bold text-gray-900">MiniHire AI</a>
                    <span className="text-gray-400">/</span>
                    <span className="text-sm text-gray-600">Upload Resume</span>
                  </div>
                  {user && (
                    <span className="text-xs text-gray-500">{user.email}</span>
                  )}
                </div>
              </div>
              <ResumeUploadPage onCandidateCreated={setCandidateId} />
            </div>
          </ProtectedRoute>
        }
      />

      {/* Protected dashboard routes */}
      <Route
        element={
          <ProtectedRoute>
            <DashboardLayout />
          </ProtectedRoute>
        }
      >
        <Route path="/dashboard"       element={<DashboardOverviewPage candidateId={candidateId} />} />
        <Route path="/resume/analysis" element={<ResumeAnalysisPage candidateId={candidateId} />} />
        <Route path="/recommendations" element={<JobRecommendationsPage candidateId={candidateId} />} />
        <Route path="/jobs"            element={<ExploreJobsPage candidateId={candidateId} />} />
        <Route path="/jobs/:jobId"     element={<JobDetailPage />} />
        <Route path="/skills"          element={<SkillAnalysisPage candidateId={candidateId} />} />
        <Route path="/history"         element={<DashboardOverviewPage candidateId={candidateId} />} />
        <Route path="/agent"           element={<AgentPage candidateId={candidateId} />} />
        <Route
          path="/settings"
          element={
            <SettingsPage
              candidateId={candidateId}
              email={user?.email}
              onClear={() => setCandidateId(null)}
              onSignOut={signOut}
            />
          }
        />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <AppRoutes />
      </BrowserRouter>
    </AuthProvider>
  )
}

function SettingsPage({
  candidateId, email, onClear, onSignOut,
}: {
  candidateId: number | null
  email?: string
  onClear: () => void
  onSignOut: () => void
}) {
  return (
    <div className="p-8 max-w-2xl mx-auto">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Settings</h1>

      <div className="bg-white rounded-xl border border-gray-200 p-6 mb-4">
        <h2 className="font-semibold text-gray-800 mb-3">Account</h2>
        <p className="text-sm text-gray-600 mb-1">
          Signed in as: <span className="font-medium text-gray-900">{email}</span>
        </p>
        <p className="text-sm text-gray-600 mb-4">
          Candidate ID: <code className="bg-gray-100 px-1.5 py-0.5 rounded text-xs">{candidateId ?? 'None — upload a resume first'}</code>
        </p>
        <div className="flex gap-3">
          {candidateId && (
            <button
              onClick={onClear}
              className="px-4 py-2 text-sm bg-yellow-50 text-yellow-700 border border-yellow-200 rounded-lg hover:bg-yellow-100 transition-colors"
            >
              Clear resume session
            </button>
          )}
          <button
            onClick={onSignOut}
            className="px-4 py-2 text-sm bg-red-50 text-red-700 border border-red-200 rounded-lg hover:bg-red-100 transition-colors"
          >
            Sign out
          </button>
        </div>
      </div>

      <div className="bg-yellow-50 border border-yellow-200 rounded-xl p-4">
        <p className="text-sm text-yellow-800">
          <strong>Note:</strong> Job data is demo/fictional. Match scores are estimates based on
          semantic similarity and skill overlap — not hiring predictions.
        </p>
      </div>
    </div>
  )
}

export default App
