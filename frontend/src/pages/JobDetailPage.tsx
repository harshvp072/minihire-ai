import React, { useEffect, useState } from 'react';
import { useParams, useSearchParams, Link } from 'react-router-dom';
import {
  Briefcase, MapPin, ExternalLink, Zap, CheckCircle,
  XCircle, TrendingUp, ArrowLeft, Lightbulb,
} from 'lucide-react';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { Alert } from '../components/ui/Alert';
import { ScoreRing } from '../components/ui/ScoreRing';
import { api, extractMessage } from '../services/api';
import { experienceLabel, employmentLabel } from '../utils/format';
import type { Job, MatchAnalysis } from '../types';

export function JobDetailPage() {
  const { jobId } = useParams<{ jobId: string }>();
  const [searchParams] = useSearchParams();
  const candidateId = searchParams.get('candidate') ? Number(searchParams.get('candidate')) : null;

  const [job, setJob] = useState<Job | null>(null);
  const [analysis, setAnalysis] = useState<MatchAnalysis | null>(null);
  const [loadingJob, setLoadingJob] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!jobId) return;
    api.getJob(Number(jobId))
      .then(setJob)
      .catch(err => setError(extractMessage(err)))
      .finally(() => setLoadingJob(false));
  }, [jobId]);

  const analyzeMatch = async () => {
    if (!candidateId || !jobId) return;
    setAnalyzing(true);
    setError(null);
    try {
      const result = await api.analyzeMatch(candidateId, Number(jobId));
      setAnalysis(result);
    } catch (err) {
      setError(extractMessage(err));
    } finally {
      setAnalyzing(false);
    }
  };

  if (loadingJob) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-navy-700" />
      </div>
    );
  }

  if (!job) return <div className="p-8 text-gray-500">Job not found.</div>;

  return (
    <div className="max-w-4xl mx-auto px-6 py-8">
      {/* Back */}
      <Link to="/jobs" className="inline-flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700 mb-6">
        <ArrowLeft className="h-4 w-4" /> Back to Jobs
      </Link>

      {error && <Alert type="error" message={error} onClose={() => setError(null)} className="mb-4" />}

      {/* Job header */}
      <Card className="mb-6">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900 mb-1">{job.title}</h1>
            <p className="text-lg text-gray-700">{job.company}</p>
            <div className="flex flex-wrap gap-3 mt-3 text-sm text-gray-500">
              <span className="flex items-center gap-1"><MapPin className="h-4 w-4" />{job.location}</span>
              <span className="flex items-center gap-1"><Briefcase className="h-4 w-4" />{experienceLabel(job.experience_level)}</span>
              <Badge variant="blue">{employmentLabel(job.employment_type)}</Badge>
              <Badge variant="gray">{job.source}</Badge>
            </div>
          </div>
          {candidateId && (
            <Button onClick={analyzeMatch} loading={analyzing} size="lg">
              <TrendingUp className="h-5 w-5" />
              Analyze My Match
            </Button>
          )}
        </div>

        {job.application_url && (
          <a
            href={job.application_url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 mt-4 text-sm text-navy-700 hover:underline"
          >
            <ExternalLink className="h-4 w-4" /> Apply on company website
          </a>
        )}
      </Card>

      <div className="grid md:grid-cols-3 gap-6">
        {/* Main content */}
        <div className="md:col-span-2 space-y-6">
          {/* Description */}
          <Card>
            <h2 className="font-semibold text-gray-900 mb-3">Job Description</h2>
            <p className="text-sm text-gray-700 leading-relaxed whitespace-pre-line">{job.description}</p>
          </Card>

          {/* Match analysis */}
          {analysis && <MatchAnalysisPanel analysis={analysis} />}
        </div>

        {/* Skills sidebar */}
        <div className="space-y-4">
          <Card>
            <h3 className="font-semibold text-gray-900 mb-3 text-sm">Required Skills</h3>
            <div className="flex flex-wrap gap-1.5">
              {job.required_skills.map(s => (
                <Badge key={s} variant="blue" size="sm">{s}</Badge>
              ))}
              {job.required_skills.length === 0 && (
                <p className="text-xs text-gray-400">Not specified</p>
              )}
            </div>
          </Card>
          <Card>
            <h3 className="font-semibold text-gray-900 mb-3 text-sm">Preferred Skills</h3>
            <div className="flex flex-wrap gap-1.5">
              {job.preferred_skills.map(s => (
                <Badge key={s} variant="violet" size="sm">{s}</Badge>
              ))}
              {job.preferred_skills.length === 0 && (
                <p className="text-xs text-gray-400">Not specified</p>
              )}
            </div>
          </Card>
          {!candidateId && (
            <Card className="border-dashed border-2 text-center">
              <p className="text-sm text-gray-500 mb-3">Upload your resume to see your match score</p>
              <Link to="/resume/upload">
                <Button size="sm">Upload Resume</Button>
              </Link>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}

function MatchAnalysisPanel({ analysis }: { analysis: MatchAnalysis }) {
  return (
    <Card>
      <h2 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
        <Zap className="h-4 w-4 text-blue-500" /> Match Analysis
      </h2>

      {/* Score */}
      <div className="flex items-center gap-6 mb-5">
        <ScoreRing score={analysis.score_breakdown.final_score} size="lg" label="Overall" />
        <div className="flex-1 space-y-2">
          <ScoreBar label="Semantic Similarity" value={analysis.score_breakdown.semantic_score} />
          <ScoreBar label="Required Skills" value={analysis.score_breakdown.required_skill_score} />
          <ScoreBar label="Preferred Skills" value={analysis.score_breakdown.preferred_skill_score} />
        </div>
      </div>

      {analysis.summary && (
        <div className="p-3 bg-blue-50 rounded-lg mb-4">
          <p className="text-sm text-blue-800 leading-relaxed">{analysis.summary}</p>
        </div>
      )}

      {/* Matched skills */}
      {analysis.matched_skills.length > 0 && (
        <div className="mb-4">
          <p className="text-xs font-semibold text-gray-500 mb-2 flex items-center gap-1">
            <CheckCircle className="h-3.5 w-3.5 text-green-500" /> MATCHED SKILLS
          </p>
          <div className="flex flex-wrap gap-1.5">
            {analysis.matched_skills.map(s => <Badge key={s} variant="green" size="sm">{s}</Badge>)}
          </div>
        </div>
      )}

      {/* Missing skills */}
      {analysis.missing_skills.length > 0 && (
        <div className="mb-4">
          <p className="text-xs font-semibold text-gray-500 mb-2 flex items-center gap-1">
            <XCircle className="h-3.5 w-3.5 text-red-400" /> SKILLS TO DEVELOP
          </p>
          <div className="flex flex-wrap gap-1.5">
            {analysis.missing_skills.map(s => <Badge key={s} variant="red" size="sm">{s}</Badge>)}
          </div>
        </div>
      )}

      {/* Suggestions */}
      {analysis.improvement_suggestions.length > 0 && (
        <div>
          <p className="text-xs font-semibold text-gray-500 mb-2 flex items-center gap-1">
            <Lightbulb className="h-3.5 w-3.5 text-yellow-500" /> IMPROVEMENT SUGGESTIONS
          </p>
          <ul className="space-y-1">
            {analysis.improvement_suggestions.map((s, i) => (
              <li key={i} className="text-xs text-gray-700 flex items-start gap-2">
                <span className="text-yellow-500 mt-0.5">•</span> {s}
              </li>
            ))}
          </ul>
        </div>
      )}

      <p className="text-xs text-gray-400 mt-4 italic">{analysis.disclaimer}</p>
    </Card>
  );
}

function ScoreBar({ label, value }: { label: string; value: number }) {
  const color = value >= 70 ? 'bg-green-500' : value >= 45 ? 'bg-yellow-500' : 'bg-red-400';
  return (
    <div>
      <div className="flex justify-between text-xs text-gray-600 mb-1">
        <span>{label}</span>
        <span className="font-medium">{Math.round(value)}%</span>
      </div>
      <div className="h-1.5 bg-gray-200 rounded-full overflow-hidden">
        <div className={`h-full rounded-full ${color}`} style={{ width: `${value}%` }} />
      </div>
    </div>
  );
}
