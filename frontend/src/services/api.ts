/**
 * API client for MiniHire AI backend.
 * All requests go through Vite's proxy to http://localhost:8000.
 * The Supabase JWT is attached to every request via an Axios interceptor.
 */
import axios from 'axios'
import { supabase } from '../lib/supabase'
import type {
  AgentChatResponse,
  AgentMessage,
  CandidateProfile,
  DashboardData,
  HealthStatus,
  Job,
  JobListResponse,
  MatchAnalysis,
  ParsedResume,
  RecommendationResponse,
  ResumeUploadResponse,
  SkillGapAnalysis,
} from '../types'

const BASE = '/api'

const http = axios.create({
  baseURL: BASE,
  timeout: 60_000,
})

// ─── Auth interceptor — attach Supabase JWT to every request ─────────────────
http.interceptors.request.use(async (config) => {
  const { data } = await supabase.auth.getSession()
  const token = data.session?.access_token
  if (token) {
    config.headers = config.headers ?? {}
    config.headers['Authorization'] = `Bearer ${token}`
  }
  return config
})

// ─── Error helper ─────────────────────────────────────────────────────────────
export function extractMessage(err: unknown): string {
  if (axios.isAxiosError(err)) {
    const detail = err.response?.data?.detail
    if (typeof detail === 'string') return detail
    if (Array.isArray(detail)) return detail.map((d: { msg?: string }) => d.msg).join('; ')
  }
  if (err instanceof Error) return err.message
  return 'An unexpected error occurred.'
}

export const api = {
  // ── Health ────────────────────────────────────────────────────────────────
  async health(): Promise<HealthStatus> {
    const { data } = await axios.get('/health')
    return data
  },

  // ── Resume ────────────────────────────────────────────────────────────────
  async uploadResume(file: File): Promise<ResumeUploadResponse> {
    const form = new FormData()
    form.append('file', file)
    const { data } = await http.post<ResumeUploadResponse>('/resume/upload', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 120_000,
    })
    return data
  },

  async getProfile(candidateId: number): Promise<CandidateProfile> {
    const { data } = await http.get<CandidateProfile>(`/resume/${candidateId}`)
    return data
  },

  async getMyProfile(): Promise<CandidateProfile> {
    const { data } = await http.get<CandidateProfile>('/resume/me')
    return data
  },

  async updateProfile(candidateId: number, updates: Partial<ParsedResume & { full_name?: string }>): Promise<CandidateProfile> {
    const { data } = await http.put(`/resume/${candidateId}/profile`, updates)
    return data
  },

  // ── Jobs ──────────────────────────────────────────────────────────────────
  async listJobs(params?: {
    page?: number
    page_size?: number
    location?: string
    experience_level?: string
    employment_type?: string
  }): Promise<JobListResponse> {
    const { data } = await http.get<JobListResponse>('/jobs', { params })
    return data
  },

  async getJob(jobId: number): Promise<Job> {
    const { data } = await http.get<Job>(`/jobs/${jobId}`)
    return data
  },

  async searchJobs(query: {
    query?: string
    skills?: string[]
    location?: string
    experience_level?: string
    employment_type?: string
    page?: number
    page_size?: number
  }): Promise<JobListResponse> {
    const { data } = await http.post<JobListResponse>('/jobs/search', query)
    return data
  },

  // ── Recommendations ───────────────────────────────────────────────────────
  async getRecommendations(candidateId: number): Promise<RecommendationResponse> {
    const { data } = await http.get<RecommendationResponse>(
      `/recommendations/${candidateId}`,
      { timeout: 180_000 }
    )
    return data
  },

  async refreshRecommendations(candidateId: number): Promise<RecommendationResponse> {
    const { data } = await http.post<RecommendationResponse>(
      `/recommendations/${candidateId}/refresh`,
      {},
      { timeout: 180_000 }
    )
    return data
  },

  async analyzeMatch(candidateId: number, jobId: number): Promise<MatchAnalysis> {
    const { data } = await http.post<MatchAnalysis>('/match/analyze', {
      candidate_id: candidateId,
      job_id: jobId,
    }, { timeout: 120_000 })
    return data
  },

  // ── Skills ────────────────────────────────────────────────────────────────
  async getSkills(candidateId: number) {
    const { data } = await http.get(`/skills/${candidateId}`)
    return data
  },

  async gapAnalysis(candidateId: number, jobId: number): Promise<SkillGapAnalysis> {
    const { data } = await http.post<SkillGapAnalysis>('/skills/gap-analysis', {
      candidate_id: candidateId,
      job_id: jobId,
    })
    return data
  },

  // ── Dashboard ─────────────────────────────────────────────────────────────
  async getDashboard(candidateId: number): Promise<DashboardData> {
    const { data } = await http.get<DashboardData>(`/dashboard/${candidateId}`)
    return data
  },

  // ── Agent ─────────────────────────────────────────────────────────────────
  async agentChat(
    message: string,
    candidateId: number | null,
    history: AgentMessage[]
  ): Promise<AgentChatResponse> {
    const { data } = await http.post<AgentChatResponse>('/agent/chat', {
      message,
      candidate_id: candidateId,
      conversation_history: history,
    }, { timeout: 120_000 })
    return data
  },
}
