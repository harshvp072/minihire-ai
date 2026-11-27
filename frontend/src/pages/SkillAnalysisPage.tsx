import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { BarChart2, CheckCircle, XCircle, Lightbulb, Upload } from 'lucide-react';
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell,
} from 'recharts';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { Alert } from '../components/ui/Alert';
import { api, extractMessage } from '../services/api';

interface PageProps { candidateId: number | null; }

const COLORS: Record<string, string> = {
  programming_languages: '#3b82f6',
  backend: '#8b5cf6',
  frontend: '#22c55e',
  databases: '#f59e0b',
  ai_ml: '#ef4444',
  tools: '#6b7280',
  soft_skills: '#ec4899',
};

const LABELS: Record<string, string> = {
  programming_languages: 'Languages',
  backend: 'Backend',
  frontend: 'Frontend',
  databases: 'Databases',
  ai_ml: 'AI / ML',
  tools: 'Tools',
  soft_skills: 'Soft Skills',
};

export function SkillAnalysisPage({ candidateId }: PageProps) {
  const [skillData, setSkillData] = useState<{ total_skills: number; skills_by_category: Record<string, string[]> } | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!candidateId) { setLoading(false); return; }
    api.getSkills(candidateId)
      .then(setSkillData)
      .catch(err => setError(extractMessage(err)))
      .finally(() => setLoading(false));
  }, [candidateId]);

  if (!candidateId) {
    return (
      <div className="max-w-2xl mx-auto px-6 py-16 text-center">
        <BarChart2 className="h-12 w-12 text-gray-300 mx-auto mb-4" />
        <h2 className="text-xl font-semibold text-gray-700 mb-2">No resume uploaded</h2>
        <p className="text-gray-500 mb-6">Upload your resume to see your skill analysis.</p>
        <Link to="/resume/upload"><Button>Upload Resume</Button></Link>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="animate-spin h-10 w-10 border-b-2 border-navy-700 rounded-full" />
      </div>
    );
  }

  const chartData = skillData
    ? Object.entries(skillData.skills_by_category)
        .filter(([, skills]) => skills.length > 0)
        .map(([cat, skills]) => ({
          name: LABELS[cat] || cat,
          count: skills.length,
          fill: COLORS[cat] || '#6b7280',
          skills,
        }))
    : [];

  return (
    <div className="max-w-4xl mx-auto px-6 py-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Skill Analysis</h1>
        {skillData && (
          <p className="text-gray-500 text-sm mt-1">{skillData.total_skills} skills identified across {chartData.length} categories</p>
        )}
      </div>

      {error && <Alert type="error" message={error} className="mb-6" />}

      {chartData.length > 0 && (
        <Card className="mb-6">
          <h2 className="font-semibold text-gray-900 mb-4">Skills by Category</h2>
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={chartData} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
              <XAxis dataKey="name" tick={{ fontSize: 11 }} />
              <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
              <Tooltip formatter={(v, name, props) => [`${v} skills`, props.payload.name]} />
              <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                {chartData.map((entry, i) => (
                  <Cell key={i} fill={entry.fill} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </Card>
      )}

      {/* Skills by category */}
      <div className="space-y-4">
        {chartData.map(({ name, skills, fill }) => (
          <Card key={name}>
            <div className="flex items-center gap-2 mb-3">
              <div className="w-3 h-3 rounded-full" style={{ background: fill }} />
              <h3 className="font-semibold text-gray-900 text-sm">{name}</h3>
              <Badge variant="gray" size="sm">{skills.length}</Badge>
            </div>
            <div className="flex flex-wrap gap-1.5">
              {skills.map(skill => (
                <Badge key={skill} variant="gray" size="sm">{skill}</Badge>
              ))}
            </div>
          </Card>
        ))}
      </div>

      {chartData.length === 0 && !error && (
        <div className="text-center py-16 text-gray-500">
          <BarChart2 className="h-10 w-10 mx-auto mb-3 text-gray-300" />
          <p>No skills identified. Try uploading your resume again.</p>
        </div>
      )}

      <Card className="mt-6 bg-blue-50 border-blue-200">
        <div className="flex gap-3">
          <Lightbulb className="h-5 w-5 text-blue-500 flex-shrink-0 mt-0.5" />
          <div>
            <p className="text-sm font-semibold text-blue-800 mb-1">Improve your skill profile</p>
            <p className="text-sm text-blue-700">
              Visit the <Link to="/recommendations" className="underline">Job Recommendations</Link> page to see skill gaps for specific roles,
              or use the <Link to="/agent" className="underline">AI Assistant</Link> to find jobs that match your current skill set.
            </p>
          </div>
        </div>
      </Card>
    </div>
  );
}
