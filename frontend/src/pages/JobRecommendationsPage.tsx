import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  Briefcase, MapPin, Clock, TrendingUp, RefreshCw,
  ChevronRight, Zap, AlertCircle, Filter,
} from 'lucide-react';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { Alert } from '../components/ui/Alert';
import { ScoreRing } from '../components/ui/ScoreRing';
import { api, extractMessage } from '../services/api';
import { experienceLabel, employmentLabel } from '../utils/format';
import type { JobRecommendation, RecommendationResponse } from '../types';

interface PageProps {
  candidateId: number | null;
}

type SortOrder = 'highest' | 'lowest' | 'recent';

export function JobRecommendationsPage({ candidateId }: PageProps) {
  const navigate = useNavigate();
  const [data, setData] = useState<RecommendationResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [sortOrder, setSortOrder] = useState<SortOrder>('highest');
  const [filterMinScore, setFilterMinScore] = useState(0);

  const fetchRecs = async (refresh = false) => {
    if (!candidateId) { navigate('/resume/upload'); return; }
    refresh ? setRefreshing(true) : setLoading(true);
    setError(null);
    try {
      const result = refresh
        ? await api.refreshRecommendations(candidateId)
        : await api.getRecommendations(candidateId);
      setData(result);
    } catch (err) {
      setError(extractMessage(err));
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => { fetchRecs(); }, [candidateId]);

  const sorted = [...(data?.recommendations ?? [])].filter(
    r => r.score_breakdown.final_score >= filterMinScore
  ).sort((a, b) => {
    if (sortOrder === 'highest') return b.score_breakdown.final_score - a.score_breakdown.final_score;
    if (sortOrder === 'lowest') return a.score_breakdown.final_score - b.score_breakdown.final_score;
    return 0;
  });

  if (!candidateId) {
    return (
      <div className="max-w-2xl mx-auto px-6 py-16 text-center">
        <Briefcase className="h-12 w-12 text-gray-300 mx-auto mb-4" />
        <h2 className="text-xl font-semibold text-gray-700 mb-2">No resume uploaded yet</h2>
        <p className="text-gray-500 mb-6">Upload your resume to get personalized job recommendations.</p>
        <Link to="/resume/upload"><Button>Upload Resume</Button></Link>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto px-6 py-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Job Recommendations</h1>
          {data && (
            <p className="text-gray-500 text-sm mt-1">
              {data.recommendations.length} matches from {data.total_jobs_analyzed} jobs analyzed
            </p>
          )}
        </div>
        <Button variant="secondary" onClick={() => fetchRecs(true)} loading={refreshing}>
          <RefreshCw className="h-4 w-4" />
          Refresh
        </Button>
      </div>

      {error && <Alert type="error" message={error} onClose={() => setError(null)} className="mb-6" />}

      {/* Filters */}
      <div className="flex flex-wrap gap-3 mb-6 p-4 bg-gray-50 rounded-xl border border-gray-200">
        <div className="flex items-center gap-2">
          <Filter className="h-4 w-4 text-gray-500" />
          <span className="text-sm text-gray-600 font-medium">Sort:</span>
        </div>
        {(['highest', 'lowest', 'recent'] as SortOrder[]).map(o => (
          <button
            key={o}
            onClick={() => setSortOrder(o)}
            className={`px-3 py-1 rounded-full text-xs font-medium transition-colors ${
              sortOrder === o
                ? 'bg-blue-700 text-white'
                : 'bg-white text-gray-600 border border-gray-200 hover:bg-gray-100'
            }`}
          >
            {o === 'highest' ? 'Highest match' : o === 'lowest' ? 'Lowest match' : 'Recent'}
          </button>
        ))}
        <div className="flex items-center gap-2 ml-auto">
          <span className="text-xs text-gray-500">Min score:</span>
          <select
            value={filterMinScore}
            onChange={e => setFilterMinScore(Number(e.target.value))}
            className="text-xs border border-gray-200 rounded px-2 py-1 bg-white"
          >
            {[0, 30, 50, 70].map(v => (
              <option key={v} value={v}>{v}%+</option>
            ))}
          </select>
        </div>
      </div>

      {loading && (
        <div className="flex items-center justify-center py-20">
          <div className="text-center">
            <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-700 mx-auto mb-3" />
            <p className="text-gray-500 text-sm">Generating AI recommendations...</p>
            <p className="text-gray-400 text-xs mt-1">This may take 15–30 seconds</p>
          </div>
        </div>
      )}

      {!loading && sorted.length === 0 && !error && (
        <div className="text-center py-16 text-gray-500">
          <Briefcase className="h-10 w-10 mx-auto mb-3 text-gray-300" />
          <p className="font-medium">No recommendations found</p>
          <p className="text-sm mt-1">Make sure sample jobs are seeded and try refreshing.</p>
        </div>
      )}

      <div className="space-y-4">
        {sorted.map(rec => (
          <JobCard key={rec.job_id} rec={rec} candidateId={candidateId} />
        ))}
      </div>

      <p className="text-xs text-gray-400 mt-8 text-center">
        Match scores are estimates based on semantic similarity and skill overlap — not hiring probabilities.
        Job data is demo data.
      </p>
    </div>
  );
}

function JobCard({ rec, candidateId }: { rec: JobRecommendation; candidateId: number }) {
  return (
    <Card hover className="p-0">
      <div className="p-5 flex gap-4">
        {/* Score */}
        <div className="flex-shrink-0">
          <ScoreRing score={rec.score_breakdown.final_score} size="md" label="Match" />
        </div>

        {/* Content */}
        <div className="flex-1 min-w-0">
          <div className="flex items-start justify-between gap-2">
            <div>
              <h3 className="font-semibold text-gray-900">{rec.title}</h3>
              <p className="text-sm text-gray-600">{rec.company}</p>
            </div>
            <Link
              to={`/jobs/${rec.job_id}?candidate=${candidateId}`}
              className="text-xs text-blue-700 hover:underline whitespace-nowrap flex items-center gap-1"
            >
              Details <ChevronRight className="h-3 w-3" />
            </Link>
          </div>

          <div className="flex flex-wrap gap-3 mt-2 text-xs text-gray-500">
            <span className="flex items-center gap-1"><MapPin className="h-3 w-3" />{rec.location}</span>
            <span className="flex items-center gap-1"><Briefcase className="h-3 w-3" />{experienceLabel(rec.experience_level)}</span>
            <span className="flex items-center gap-1"><Clock className="h-3 w-3" />{employmentLabel(rec.employment_type)}</span>
          </div>

          {/* Skills */}
          <div className="flex flex-wrap gap-1 mt-3">
            {rec.matched_skills.slice(0, 5).map(s => (
              <Badge key={s} variant="green" size="sm">{s}</Badge>
            ))}
            {rec.missing_skills.slice(0, 3).map(s => (
              <Badge key={s} variant="red" size="sm">{s}</Badge>
            ))}
            {(() => {
              const shown = Math.min(rec.matched_skills.length, 5) + Math.min(rec.missing_skills.length, 3)
              const total = rec.matched_skills.length + rec.missing_skills.length
              return total > shown ? (
                <Badge variant="gray" size="sm">+{total - shown} more</Badge>
              ) : null
            })()}
          </div>

          {/* AI Explanation */}
          {rec.ai_explanation && (
            <div className="mt-3 p-2 bg-blue-50 rounded-lg flex gap-2">
              <Zap className="h-3.5 w-3.5 text-blue-500 mt-0.5 flex-shrink-0" />
              <p className="text-xs text-blue-700 leading-relaxed">{rec.ai_explanation}</p>
            </div>
          )}

          {/* Score breakdown */}
          <div className="mt-3 grid grid-cols-3 gap-2">
            <ScoreItem label="Semantic" value={rec.score_breakdown.semantic_score} />
            <ScoreItem label="Required Skills" value={rec.score_breakdown.required_skill_score} />
            <ScoreItem label="Preferred Skills" value={rec.score_breakdown.preferred_skill_score} />
          </div>
        </div>
      </div>
    </Card>
  );
}

function ScoreItem({ label, value }: { label: string; value: number }) {
  const color = value >= 70 ? 'text-green-600' : value >= 45 ? 'text-yellow-600' : 'text-red-500';
  return (
    <div className="bg-gray-50 rounded px-2 py-1.5 text-center">
      <p className={`text-xs font-bold ${color}`}>{Math.round(value)}%</p>
      <p className="text-xs text-gray-400">{label}</p>
    </div>
  );
}
