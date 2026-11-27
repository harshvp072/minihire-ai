import React, { useState } from 'react'
import { NavLink } from 'react-router-dom'
import clsx from 'clsx'
import {
  LayoutDashboard, FileText, Briefcase, Search,
  BarChart2, History, Settings, Bot,
  ChevronLeft, ChevronRight, Sparkles, LogOut, User,
} from 'lucide-react'
import { useAuth } from '../../contexts/AuthContext'

interface NavItem { label: string; to: string; icon: React.ElementType }

const NAV_ITEMS: NavItem[] = [
  { label: 'Overview',          to: '/dashboard',       icon: LayoutDashboard },
  { label: 'My Resume',         to: '/resume/analysis', icon: FileText },
  { label: 'Job Recommendations', to: '/recommendations', icon: Briefcase },
  { label: 'Explore Jobs',      to: '/jobs',            icon: Search },
  { label: 'Skill Analysis',    to: '/skills',          icon: BarChart2 },
  { label: 'Match History',     to: '/history',         icon: History },
  { label: 'AI Assistant',      to: '/agent',           icon: Bot },
  { label: 'Settings',          to: '/settings',        icon: Settings },
]

export function Sidebar() {
  const [collapsed, setCollapsed] = useState(false)
  const { user, signOut } = useAuth()

  return (
    <aside className={clsx(
      'flex flex-col bg-white border-r border-gray-200 transition-all duration-200 h-screen sticky top-0',
      collapsed ? 'w-16' : 'w-60'
    )}>
      {/* Logo */}
      <div className="flex items-center gap-3 px-4 py-5 border-b border-gray-100">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-navy-700 to-violet-500 flex items-center justify-center flex-shrink-0">
          <Sparkles className="h-4 w-4 text-white" />
        </div>
        {!collapsed && (
          <span className="font-bold text-gray-900 text-sm whitespace-nowrap">MiniHire AI</span>
        )}
      </div>

      {/* Navigation */}
      <nav className="flex-1 overflow-y-auto py-4 px-2">
        <ul className="space-y-0.5">
          {NAV_ITEMS.map(({ label, to, icon: Icon }) => (
            <li key={to}>
              <NavLink
                to={to}
                className={({ isActive }) => clsx(
                  'flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors',
                  isActive
                    ? 'bg-blue-50 text-blue-700'
                    : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
                )}
                title={collapsed ? label : undefined}
              >
                <Icon className="h-4 w-4 flex-shrink-0" />
                {!collapsed && <span>{label}</span>}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>

      {/* User info + sign out */}
      <div className="border-t border-gray-100 p-3">
        {!collapsed && user && (
          <div className="flex items-center gap-2 px-2 py-1.5 mb-2">
            <div className="w-7 h-7 rounded-full bg-blue-100 flex items-center justify-center flex-shrink-0">
              <User className="h-3.5 w-3.5 text-blue-600" />
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-xs font-medium text-gray-900 truncate">
                {user.user_metadata?.full_name || 'User'}
              </p>
              <p className="text-xs text-gray-400 truncate">{user.email}</p>
            </div>
          </div>
        )}
        <button
          onClick={signOut}
          title="Sign out"
          className={clsx(
            'flex items-center gap-2 w-full px-3 py-2 rounded-lg text-sm text-gray-600',
            'hover:bg-red-50 hover:text-red-600 transition-colors',
            collapsed && 'justify-center'
          )}
        >
          <LogOut className="h-4 w-4 flex-shrink-0" />
          {!collapsed && <span>Sign out</span>}
        </button>
      </div>

      {/* Collapse toggle */}
      <button
        onClick={() => setCollapsed(!collapsed)}
        className="flex items-center justify-center h-9 border-t border-gray-100 text-gray-400 hover:text-gray-600 hover:bg-gray-50 transition-colors"
      >
        {collapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
      </button>
    </aside>
  )
}
