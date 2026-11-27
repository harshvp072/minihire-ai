import React, { useState } from 'react'
import { NavLink } from 'react-router-dom'
import clsx from 'clsx'
import {
  LayoutDashboard, FileText, Briefcase, Search,
  BarChart2, History, Settings, Bot,
  ChevronLeft, ChevronRight, Sparkles, LogOut,
  User, Upload,
} from 'lucide-react'
import { useAuth } from '../../contexts/AuthContext'

interface NavItem {
  label: string
  to: string
  icon: React.ElementType
  end?: boolean        // exact match for active state
}

const NAV_ITEMS: NavItem[] = [
  { label: 'Overview',            to: '/dashboard',        icon: LayoutDashboard, end: true },
  { label: 'Upload Resume',       to: '/resume/upload',    icon: Upload,          end: true },
  { label: 'My Resume',           to: '/resume/analysis',  icon: FileText,        end: true },
  { label: 'Job Recommendations', to: '/recommendations',  icon: Briefcase },
  { label: 'Explore Jobs',        to: '/jobs',             icon: Search,          end: true },
  { label: 'Skill Analysis',      to: '/skills',           icon: BarChart2 },
  { label: 'Match History',       to: '/history',          icon: History },
  { label: 'AI Assistant',        to: '/agent',            icon: Bot },
  { label: 'Settings',            to: '/settings',         icon: Settings },
]

export function Sidebar() {
  const [collapsed, setCollapsed] = useState(false)
  const { user, signOut } = useAuth()

  return (
    <aside
      className={clsx(
        'flex flex-col bg-white border-r border-gray-200 transition-all duration-300 h-screen sticky top-0 z-30',
        collapsed ? 'w-[64px]' : 'w-[240px]'
      )}
    >
      {/* ── Logo ─────────────────────────────────────────────────────────── */}
      <div className="flex items-center gap-3 px-4 py-[18px] border-b border-gray-100 flex-shrink-0">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-700 to-violet-500 flex items-center justify-center flex-shrink-0 shadow-sm">
          <Sparkles className="h-4 w-4 text-white" />
        </div>
        {!collapsed && (
          <span className="font-bold text-gray-900 text-sm whitespace-nowrap tracking-tight">
            MiniHire AI
          </span>
        )}
      </div>

      {/* ── Navigation ───────────────────────────────────────────────────── */}
      <nav className="flex-1 overflow-y-auto py-3 px-2 scrollbar-thin">
        <ul className="space-y-[2px]">
          {NAV_ITEMS.map(({ label, to, icon: Icon, end }) => (
            <li key={to}>
              <NavLink
                to={to}
                end={end}
                title={collapsed ? label : undefined}
                className={({ isActive }) =>
                  clsx(
                    'flex items-center gap-3 px-3 py-[8px] rounded-lg text-sm font-medium transition-colors duration-150',
                    isActive
                      ? 'bg-blue-50 text-blue-700'
                      : 'text-gray-500 hover:bg-gray-100 hover:text-gray-900'
                  )
                }
              >
                <Icon className="h-[18px] w-[18px] flex-shrink-0" />
                {!collapsed && <span className="truncate">{label}</span>}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>

      {/* ── User info + sign-out ──────────────────────────────────────────── */}
      <div className="border-t border-gray-100 p-3 flex-shrink-0">
        {!collapsed && user && (
          <div className="flex items-center gap-2.5 px-2 py-2 mb-1 rounded-lg bg-gray-50">
            <div className="w-7 h-7 rounded-full bg-blue-100 flex items-center justify-center flex-shrink-0">
              <User className="h-3.5 w-3.5 text-blue-600" />
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-xs font-semibold text-gray-800 truncate leading-tight">
                {user.user_metadata?.full_name || 'User'}
              </p>
              <p className="text-[11px] text-gray-400 truncate leading-tight">{user.email}</p>
            </div>
          </div>
        )}

        <button
          onClick={signOut}
          title="Sign out"
          className={clsx(
            'flex items-center gap-2.5 w-full px-3 py-2 rounded-lg text-sm text-gray-500',
            'hover:bg-red-50 hover:text-red-600 transition-colors duration-150',
            collapsed && 'justify-center'
          )}
        >
          <LogOut className="h-4 w-4 flex-shrink-0" />
          {!collapsed && <span>Sign out</span>}
        </button>
      </div>

      {/* ── Collapse toggle ───────────────────────────────────────────────── */}
      <button
        onClick={() => setCollapsed(c => !c)}
        className="flex items-center justify-center h-9 border-t border-gray-100 text-gray-400 hover:text-gray-600 hover:bg-gray-50 transition-colors flex-shrink-0"
        title={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
      >
        {collapsed
          ? <ChevronRight className="h-4 w-4" />
          : <ChevronLeft className="h-4 w-4" />
        }
      </button>
    </aside>
  )
}
