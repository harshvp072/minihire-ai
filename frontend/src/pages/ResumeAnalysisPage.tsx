import React, { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  User, Mail, Phone, GraduationCap, Briefcase, Code, FolderOpen,
  Award, Save, ChevronRight, AlertCircle,
} from 'lucide-react';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { Alert } from '../components/ui/Alert';
import { api, extractMessage } from '../services/api';
import type { CandidateProfile } from '../types';

const SKILL_CATEGORIES: { key: keyof NonNullable<CandidateProfile['parsed_profile']>['skills']; label: string; color: BadgeVariant }[] = [
  { key: 'programming_languages', label: 'Programming Languages', color: 'blue' },
  { key: 'backend', label: 'Backend', color: 'violet' },
  { key: 'frontend', label: 'Frontend', color: 'green' },
  { key: 'databases', label: 'Databases', color: 'yellow' },
  { key: 'ai_ml', label: 'AI / ML', color: 'red' },
  { key: 'tools', label: 'Tools & Technologies', color: 'gray' },
  { key: 'soft_skills', label: 'Soft Skills', color: 'gray' },
];

type BadgeVariant = 'blue' | 'green' | 'yellow' | 'red' | 'gray' | 'violet';

interface PageProps {
  candidateId: number | null;
}

export function ResumeAnalysisPage({ candidateId }: PageProps) {
  const navigate = useNavigate();
  const [profile, setProfile] = useState<CandidateProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saveSuccess, setSaveSuccess] = useState(false);

  useEffect(() => {
    if (!candidateId) {
      navigate('/resume/upload');
      return;
    }
    setLoading(true);
    api.getProfile(candidateId)
      .then(setProfile)
      .catch(err => setError(extractMessage(err)))
      .finally(() => setLoading(false));
  }, [candidateId]);

  const handleSave = async () => {
    if (!profile || !candidateId) return;
    setSaving(true);
    setSaveSuccess(false);
    try {
      const payload = {
        full_name: profile.full_name ?? undefined,
        ...(profile.parsed_profile ?? {}),
      }
      await api.updateProfile(candidateId, payload);
      setSaveSuccess(true);
      setTimeout(() => setSaveSuccess(false), 3000);
    } catch (err) {
      setError(extractMessage(err));
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="text-center">
          <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-700 mx-auto mb-3" />
          <p className="text-gray-500 text-sm">Loading your profile...</p>
        </div>
      </div>
    );
  }

  if (!profile) return null;
  const parsed = profile.parsed_profile;

  return (
    <div className="max-w-4xl mx-auto px-6 py-8">
      {/* Header */}
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Resume Analysis</h1>
          <p className="text-gray-500 text-sm mt-1">AI-extracted information from your resume</p>
        </div>
        <div className="flex gap-3">
          <Link to="/recommendations">
            <Button variant="secondary">
              View Job Matches <ChevronRight className="h-4 w-4" />
            </Button>
          </Link>
          <Button onClick={handleSave} loading={saving}>
            <Save className="h-4 w-4" />
            Save Profile
          </Button>
        </div>
      </div>

      {error && <Alert type="error" message={error} onClose={() => setError(null)} className="mb-4" />}
      {saveSuccess && <Alert type="success" message="Profile saved successfully!" className="mb-4" />}

      {!parsed && (
        <Alert
          type="warning"
          title="Limited extraction"
          message="The AI could not extract detailed information from this resume. The file may be image-only or Gemini is not configured."
          className="mb-6"
        />
      )}

      <div className="space-y-6">
        {/* Personal Info */}
        <Card>
          <h2 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
            <User className="h-4 w-4 text-blue-500" /> Personal Information
          </h2>
          <div className="grid md:grid-cols-2 gap-4">
            <InfoRow icon={User} label="Name" value={parsed?.name || profile.full_name} />
            <InfoRow icon={Mail} label="Email" value={parsed?.email || profile.email} />
            <InfoRow icon={Phone} label="Phone" value={parsed?.phone} />
          </div>
          {parsed?.summary && (
            <div className="mt-4 p-3 bg-gray-50 rounded-lg">
              <p className="text-sm text-gray-700 leading-relaxed">{parsed.summary}</p>
            </div>
          )}
        </Card>

        {/* Skills */}
        {parsed?.skills && (
          <Card>
            <h2 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <Code className="h-4 w-4 text-violet-500" /> Skills
              <Badge variant="violet">{profile.skills_count} total</Badge>
            </h2>
            <div className="space-y-3">
              {SKILL_CATEGORIES.map(({ key, label, color }) => {
                const skills = parsed.skills[key] as string[];
                if (!skills || skills.length === 0) return null;
                return (
                  <div key={String(key)}>
                    <p className="text-xs font-medium text-gray-500 mb-2">{label}</p>
                    <div className="flex flex-wrap gap-1.5">
                      {skills.map((skill: string) => (
                        <Badge key={skill} variant={color}>{skill}</Badge>
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>
          </Card>
        )}

        {/* Experience */}
        {parsed?.experience && parsed.experience.length > 0 && (
          <Card>
            <h2 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <Briefcase className="h-4 w-4 text-green-500" /> Experience
            </h2>
            <div className="space-y-4">
              {parsed.experience.map((exp, i) => (
                <div key={i} className="border-l-2 border-gray-200 pl-4">
                  <p className="font-medium text-gray-900">{exp.role || 'Role'}</p>
                  <p className="text-sm text-gray-600">{exp.company}{exp.duration ? ` · ${exp.duration}` : ''}</p>
                  {exp.description && <p className="text-sm text-gray-500 mt-1">{exp.description}</p>}
                </div>
              ))}
            </div>
          </Card>
        )}

        {/* Education */}
        {parsed?.education && parsed.education.length > 0 && (
          <Card>
            <h2 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <GraduationCap className="h-4 w-4 text-orange-500" /> Education
            </h2>
            <div className="space-y-3">
              {parsed.education.map((edu, i) => (
                <div key={i} className="flex justify-between">
                  <div>
                    <p className="font-medium text-gray-900">{edu.degree || 'Degree'}</p>
                    <p className="text-sm text-gray-600">{edu.institution}</p>
                  </div>
                  <div className="text-right">
                    {edu.year && <p className="text-sm text-gray-500">{edu.year}</p>}
                    {edu.gpa && <p className="text-xs text-gray-400">GPA: {edu.gpa}</p>}
                  </div>
                </div>
              ))}
            </div>
          </Card>
        )}

        {/* Projects */}
        {parsed?.projects && parsed.projects.length > 0 && (
          <Card>
            <h2 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <FolderOpen className="h-4 w-4 text-blue-500" /> Projects
            </h2>
            <div className="space-y-4">
              {parsed.projects.map((proj, i) => (
                <div key={i}>
                  <p className="font-medium text-gray-900">{proj.name}</p>
                  {proj.description && <p className="text-sm text-gray-600 mt-1">{proj.description}</p>}
                  {proj.technologies.length > 0 && (
                    <div className="flex flex-wrap gap-1 mt-2">
                      {proj.technologies.map(t => <Badge key={t} variant="gray" size="sm">{t}</Badge>)}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </Card>
        )}

        {/* Certifications */}
        {parsed?.certifications && parsed.certifications.length > 0 && (
          <Card>
            <h2 className="font-semibold text-gray-900 mb-4 flex items-center gap-2">
              <Award className="h-4 w-4 text-yellow-500" /> Certifications
            </h2>
            <div className="flex flex-wrap gap-2">
              {parsed.certifications.map(cert => (
                <Badge key={cert} variant="yellow">{cert}</Badge>
              ))}
            </div>
          </Card>
        )}
      </div>
    </div>
  );
}

function InfoRow({ icon: Icon, label, value }: { icon: React.ElementType; label: string; value?: string | null }) {
  return (
    <div className="flex items-start gap-2">
      <Icon className="h-4 w-4 text-gray-400 mt-0.5 flex-shrink-0" />
      <div>
        <p className="text-xs text-gray-500">{label}</p>
        <p className="text-sm font-medium text-gray-900">{value || <span className="text-gray-400 italic">Not found</span>}</p>
      </div>
    </div>
  );
}
