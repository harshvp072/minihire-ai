/**
 * AuthContext — provides the Supabase session, user, and auth actions
 * to the entire React tree. Wraps the app in App.tsx.
 *
 * Also persists candidateId (the backend integer PK) alongside the
 * Supabase user UUID so the rest of the app still uses numeric IDs.
 */
import React, { createContext, useContext, useEffect, useState } from 'react'
import type { Session, User } from '@supabase/supabase-js'
import { supabase } from '../lib/supabase'

interface AuthContextValue {
  session: Session | null
  user: User | null
  loading: boolean
  candidateId: number | null
  setCandidateId: (id: number | null) => void
  signOut: () => Promise<void>
}

const AuthContext = createContext<AuthContextValue | null>(null)

const CANDIDATE_KEY = 'minihire_candidate_id'

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [session, setSession] = useState<Session | null>(null)
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)
  const [candidateId, setCandidateIdState] = useState<number | null>(() => {
    const v = localStorage.getItem(CANDIDATE_KEY)
    return v ? parseInt(v, 10) : null
  })

  // Load session on mount and subscribe to auth state changes
  useEffect(() => {
    supabase.auth.getSession().then(({ data }) => {
      setSession(data.session)
      setUser(data.session?.user ?? null)
      setLoading(false)
    })

    const { data: { subscription } } = supabase.auth.onAuthStateChange((_event, session) => {
      setSession(session)
      setUser(session?.user ?? null)
      // Clear candidateId when user signs out
      if (!session) {
        localStorage.removeItem(CANDIDATE_KEY)
        setCandidateIdState(null)
      }
    })

    return () => subscription.unsubscribe()
  }, [])

  const setCandidateId = (id: number | null) => {
    if (id === null) localStorage.removeItem(CANDIDATE_KEY)
    else localStorage.setItem(CANDIDATE_KEY, String(id))
    setCandidateIdState(id)
  }

  const signOut = async () => {
    await supabase.auth.signOut()
    setCandidateId(null)
  }

  return (
    <AuthContext.Provider value={{ session, user, loading, candidateId, setCandidateId, signOut }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside <AuthProvider>')
  return ctx
}
