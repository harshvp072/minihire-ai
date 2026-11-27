import React from 'react'
import { Outlet, useLocation } from 'react-router-dom'
import { Sidebar } from './Sidebar'
import { useAuth } from '../../contexts/AuthContext'
import { Bell } from 'lucide-react'

// Map routes to human-readable page titles shown in the top header
const PAGE_TITLES: Record<string, string> = {
  '/dashboard':        'Overview',
  '/resume/upload':    'Upload Resume',
  '/resume/analysis':  'Resume Analysis',
  '/recommendations':  'Job Recommendations',
  '/jobs':             'Explore Jobs',
  '/skills':           'Skill Analysis',
  '/history':          'Match History',
  '/agent':            'AI Assistant',
  '/settings':         'Settings',
}

function getTitle(pathname: string): string {
  // Exact match first
  if (PAGE_TITLES[pathname]) return PAGE_TITLES[pathname]
  // Prefix match (e.g. /jobs/123 → "Explore Jobs")
  const prefix = Object.keys(PAGE_TITLES).find(k => pathname.startsWith(k) && k !== '/')
  return prefix ? PAGE_TITLES[prefix] : 'MiniHire AI'
}

export function DashboardLayout() {
  const { user } = useAuth()
  const location = useLocation()
  const pageTitle = getTitle(location.pathname)

  const firstName = user?.user_metadata?.full_name?.split(' ')[0]
    || user?.email?.split('@')[0]
    || 'there'

  return (
    <div className="flex min-h-screen bg-gray-50">
      {/* Sidebar — always visible on all protected pages */}
      <Sidebar />

      {/* Main content area */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">

        {/* ── Top header bar ──────────────────────────────────────────────── */}
        <header className="sticky top-0 z-20 bg-white border-b border-gray-200 flex items-center justify-between px-6 py-3 flex-shrink-0">
          {/* Page title */}
          <h2 className="text-base font-semibold text-gray-800">{pageTitle}</h2>

          {/* Right side: greeting + notification icon */}
          <div className="flex items-center gap-4">
            <span className="text-sm text-gray-500 hidden sm:block">
              Hello, <span className="font-medium text-gray-700">{firstName}</span>
            </span>
            <button
              className="relative p-1.5 rounded-lg text-gray-400 hover:bg-gray-100 hover:text-gray-600 transition-colors"
              title="Notifications"
            >
              <Bell className="h-4 w-4" />
            </button>
          </div>
        </header>

        {/* ── Page content ─────────────────────────────────────────────────── */}
        <main className="flex-1 overflow-auto">
          <Outlet />
        </main>

      </div>
    </div>
  )
}
