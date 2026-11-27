// ─── Resume / Candidate types ─────────────────────────────────────────────────

export interface SkillSet {
  programming_languages: string[];
  backend: string[];
  frontend: string[];
  databases: string[];
  ai_ml: string[];
  tools: string[];
  soft_skills: string[];
}

export interface Education {
  degree: string | null;
  institution: string | null;
  year: string | null;
  gpa: string | null;
}

export interface Experience {
  role: string | null;
  company: string | null;
  duration: string | null;
  description: string | null;
}

export interface Project {
  name: string | null;
  description: string | null;
  technologies: string[];
}

export interface ParsedResume {
  name: string | null;
  email: string | null;
  phone: string | null;
  summary: string | null;
  education: Education[];
  experience: Experience[];
  projects: Project[];
  skills: SkillSet;
  certifications: string[];
}

export interface ResumeUploadResponse {
  candidate_id: number;
  resume_id: number;
  message: string;
  parsed_profile: ParsedResume;
}

export interface CandidateProfile {
  candidate_id: number;
  full_name: string | null;
  email: string | null;
  parsed_profile: ParsedResume | null;
  skills_count: number;
  has_embedding: boolean;
}

// ─── Job types ────────────────────────────────────────────────────────────────

export interface Job {
  id: number;
  title: string;
  company: string;
  location: string;
  description: string;
  required_skills: string[];
  preferred_skills: string[];
  experience_level: string;
  employment_type: string;
  application_url: string | null;
  source: string;
  created_at: string;
}

export interface JobListResponse {
  jobs: Job[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

// ─── Recommendation types ─────────────────────────────────────────────────────

export interface ScoreBreakdown {
  semantic_score: number;
  required_skill_score: number;
  preferred_skill_score: number;
  final_score: number;
  weight_semantic: number;
  weight_required: number;
  weight_preferred: number;
}

export interface JobRecommendation {
  job_id: number;
  title: string;
  company: string;
  location: string;
  experience_level: string;
  employment_type: string;
  required_skills: string[];
  preferred_skills: string[];
  score_breakdown: ScoreBreakdown;
  matched_skills: string[];
  missing_skills: string[];
  ai_explanation: string | null;
  application_url: string | null;
}

export interface RecommendationResponse {
  candidate_id: number;
  recommendations: JobRecommendation[];
  total_jobs_analyzed: number;
}

export interface MatchAnalysis {
  candidate_id: number;
  job_id: number;
  job_title: string;
  company: string;
  score_breakdown: ScoreBreakdown;
  matched_skills: string[];
  missing_skills: string[];
  summary: string | null;
  strengths: string[];
  improvement_suggestions: string[];
  reasoning: string | null;
  disclaimer: string;
}

export interface SkillGapAnalysis {
  candidate_id: number;
  job_id: number;
  job_title: string;
  total_candidate_skills: number;
  matched_required_skills: string[];
  missing_required_skills: string[];
  matched_preferred_skills: string[];
  missing_preferred_skills: string[];
  learning_suggestions: string[];
  coverage_percent: number;
}

// ─── Dashboard types ──────────────────────────────────────────────────────────

export interface DashboardData {
  candidate_id: number;
  full_name: string;
  email: string;
  resume_status: {
    has_resume: boolean;
    has_embedding: boolean;
    filename: string | null;
    uploaded_at: string | null;
  };
  stats: {
    skills_identified: number;
    jobs_analyzed: number;
    average_match_score: number;
    total_jobs_available: number;
  };
  skills_by_category: Record<string, string[]>;
  top_matches: Array<{
    job_id: number;
    title: string;
    company: string;
    location: string;
    final_score: number;
    matched_at: string;
  }>;
}

// ─── Agent types ──────────────────────────────────────────────────────────────

export interface AgentMessage {
  role: 'user' | 'assistant';
  content: string;
}

export interface AgentChatResponse {
  response: string;
  tool_calls: Array<{
    tool_name: string;
    arguments: Record<string, unknown>;
    result: unknown;
  }>;
  candidate_id: number | null;
}

// ─── Health ───────────────────────────────────────────────────────────────────

export interface HealthStatus {
  status: string;
  app: string;
  version: string;
  environment: string;
  gemini_configured: boolean;
  vector_store_ready: boolean;
  vector_store_size: number;
}
