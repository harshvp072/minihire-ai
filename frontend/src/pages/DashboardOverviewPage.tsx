import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  FileText, Briefcase, TrendingUp, Award,
  ArrowRight, Upload, PieChart, Zap,
} from 'lucide-react';
import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis,
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell,
} from 'recharts';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { Alert } from '../components/ui/Alert';
import { api, extractMessage } from '../services/api';
import type { DashboardData } from '../types';

interface PageProps { candidateId: number | null; }

const SKILL_COLORS: Record<string, string> = {
  programming_languages: '#3b82f6',
  backend: '#8b5cf6',
  frontend: '#22c55e',
  databases: '#f59e0b',
  ai_ml: '#ef4444',
  tools: '#6b7280',
  soft_skills: '#ec4899',
};

export function DashboardOverviewPage({ candidateId }: PageProps) {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!candidateId) { setLoading(false); return; }
    api.getDashboard(candidateId)
      .then(setData)
      .catch(err => setError(extractMessage(err)))
      .finally(() => setLoading(false));
  }, [candidateId]);

  if (!candidateId) {
    return (
      <div className="max-w-2xl mx-auto px-6 py-16 text-center">
        <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <Upload className="h-8 w-8 text-gray-400" />
        </div>
        <h2 className="text-xl font-semibold text-gray-800 mb-2">Welcome to MiniHire AI</h2>
        <p className="text-gray-500 mb-6">Upload your resume to get started with AI-powered job matching.</p>
        <Link to="/resume/upload">
          <Button size="lg"><Upload className="h-5 w-5" /> Upload Resume</Button>
        </Link>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="animate-spin h-10 w-10 border-b-2 border-blue-700 rounded-full" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-6">
        <Alert type="error" message={error} />
      </div>
    );
  }

  if (!data) return null;

  const skillChartData = Object.entries(data.skills_by_category)
    .filter(([, skills]) => skills.length > 0)
    .map(([category, skills]) => ({
      category: category.replaceAll('_', ' '),
      count: skills.length,
      fill: SKILL_COLORS[category] || '#6b7280',
    }));

  const RADAR_LABELS: Record<string, string> = {
    'programming languages': 'Languages',
    'backend': 'Backend',
    'frontend': 'Frontend',
    'databases': 'Databases',
    'ai ml': 'AI/ML',
    'tools': 'Tools',
    'soft skills': 'Soft Skills',
  }

  const radarData = skillChartData.map(d => ({
    subject: RADAR_LABELS[d.category] || d.category,
    value: d.count,
    fullMark: 10,
  }));

  return (
    <div className="p-6 max-w-6xl mx-auto">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">
          Welcome back, {data.full_name?.split(' ')[0] || 'there'} 👋
        </h1>
        <p className="text-gray-500 text-sm mt-1">Here's an overview of your career profile</p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
        <StatCard
          icon={FileText}
          label="Resume Status"
          value={data.resume_status.has_resume ? 'Uploaded' : 'Not uploaded'}
          color="text-blue-600"
          bg="bg-blue-50"
          sub={data.resume_status.has_embedding ? 'Embedding ready' : 'No embedding'}
        />
        <StatCard
          icon={Briefcase}
          label="Jobs Analyzed"
          value={String(data.stats.jobs_analyzed)}
          color="text-violet-600"
          bg="bg-violet-50"
          sub={`of ${data.stats.total_jobs_available} available`}
        />
        <StatCard
          icon={TrendingUp}
          label="Avg Match Score"
          value={data.stats.average_match_score > 0 ? `${data.stats.average_match_score}%` : '—'}
          color="text-green-600"
          bg="bg-green-50"
          sub="Across analyzed jobs"
        />
        <StatCard
          icon={Award}
          label="Skills Identified"
          value={String(data.stats.skills_identified)}
          color="text-orange-600"
          bg="bg-orange-50"
          sub="Across all categories"
        />
      </div>

      <div className="grid md:grid-cols-2 gap-6 mb-6">
        {/* Skills chart */}
        {skillChartData.length > 0 && (
          <Card>
            <h2 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <PieChart className="h-4 w-4 text-violet-500" /> Skills Distribution
            </h2>
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={skillChartData} layout="vertical" margin={{ left: 20 }}>
                <XAxis type="number" tick={{ fontSize: 11 }} />
                <YAxis type="category" dataKey="category" tick={{ fontSize: 11 }} width={100} />
                <Tooltip formatter={(v) => [`${v} skills`, '']} />
                <Bar dataKey="count" radius={[0, 4, 4, 0]}>
                  {skillChartData.map((entry, i) => (
                    <Cell key={i} fill={entry.fill} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Card>
        )}

        {/* Radar chart */}
        {radarData.length >= 3 && (
          <Card>
            <h2 className="font-semibold text-gray-900 mb-4">Skill Coverage Radar</h2>
            <ResponsiveContainer width="100%" height={220}>
              <RadarChart data={radarData}>
                <PolarGrid />
                <PolarAngleAxis dataKey="subject" tick={{ fontSize: 11 }} />
                <Radar name="Skills" dataKey="value" stroke="#3b5bdb" fill="#3b5bdb" fillOpacity={0.15} />
              </RadarChart>
            </ResponsiveContainer>
          </Card>
        )}
      </div>

      {/* Top matches */}
      {data.top_matches.length > 0 && (
        <Card>
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-semibold text-gray-900 flex items-center gap-2">
              <Zap className="h-4 w-4 text-blue-500" /> Top Job Matches
            </h2>
            <Link to="/recommendations" className="text-sm text-blue-700 hover:underline flex items-center gap-1">
              View all <ArrowRight className="h-3 w-3" />
            </Link>
          </div>
          <div className="space-y-3">
            {data.top_matches.slice(0, 5).map(match => (
              <div key={match.job_id} className="flex items-center justify-between py-2 border-b last:border-0 border-gray-50">
                <div>
                  <Link
                    to={`/jobs/${match.job_id}?candidate=${candidateId}`}
                    className="text-sm font-medium text-gray-900 hover:text-blue-700"
                  >
                    {match.title}
                  </Link>
                  <p className="text-xs text-gray-500">{match.company} · {match.location}</p>
                </div>
                <span className={`text-sm font-bold ${
                  match.final_score >= 70 ? 'text-green-600' :
                  match.final_score >= 45 ? 'text-yellow-600' : 'text-red-500'
                }`}>
                  {match.final_score}%
                </span>
              </div>
            ))}
          </div>
        </Card>
      )}

      {/* Quick actions */}
      <div className="mt-6 grid md:grid-cols-3 gap-4">
        <Link to="/resume/upload">
          <Card hover className="text-center py-4">
            <FileText className="h-6 w-6 text-blue-500 mx-auto mb-2" />
            <p className="text-sm font-medium text-gray-700">Update Resume</p>
          </Card>
        </Link>
        <Link to="/recommendations">
          <Card hover className="text-center py-4">
            <Briefcase className="h-6 w-6 text-violet-500 mx-auto mb-2" />
            <p className="text-sm font-medium text-gray-700">Job Recommendations</p>
          </Card>
        </Link>
        <Link to="/agent">
          <Card hover className="text-center py-4">
            <Zap className="h-6 w-6 text-orange-500 mx-auto mb-2" />
            <p className="text-sm font-medium text-gray-700">Ask AI Assistant</p>
          </Card>
        </Link>
      </div>
    </div>
  );
}

function StatCard({ icon: Icon, label, value, color, bg, sub }: {
  icon: React.ElementType; label: string; value: string; color: string; bg: string; sub?: string;
}) {
  return (
    <Card>
      <div className={`w-9 h-9 rounded-lg ${bg} flex items-center justify-center mb-3`}>
        <Icon className={`h-5 w-5 ${color}`} />
      </div>
      <p className="text-xs text-gray-500">{label}</p>
      <p className={`text-xl font-bold mt-0.5 ${color}`}>{value}</p>
      {sub && <p className="text-xs text-gray-400 mt-0.5">{sub}</p>}
    </Card>
  );
}
