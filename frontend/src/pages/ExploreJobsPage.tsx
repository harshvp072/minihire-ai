import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Search, MapPin, Briefcase, ChevronRight, Filter } from 'lucide-react';
import { Card } from '../components/ui/Card';
import { Badge } from '../components/ui/Badge';
import { Button } from '../components/ui/Button';
import { Alert } from '../components/ui/Alert';
import { api, extractMessage } from '../services/api';
import { experienceLabel, employmentLabel } from '../utils/format';
import type { Job, JobListResponse } from '../types';

interface PageProps { candidateId: number | null; }

export function ExploreJobsPage({ candidateId }: PageProps) {
  const [result, setResult] = useState<JobListResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [query, setQuery] = useState('');
  const [location, setLocation] = useState('');
  const [expLevel, setExpLevel] = useState('');
  const [empType, setEmpType] = useState('');
  const [page, setPage] = useState(1);

  const search = async (p = 1) => {
    setLoading(true);
    setError(null);
    try {
      const r = await api.searchJobs({
        query: query || undefined,
        location: location || undefined,
        experience_level: expLevel || undefined,
        employment_type: empType || undefined,
        page: p,
        page_size: 10,
      });
      setResult(r);
      setPage(p);
    } catch (err) {
      setError(extractMessage(err));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { search(); }, []);

  return (
    <div className="max-w-5xl mx-auto px-6 py-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Explore Jobs</h1>
        <p className="text-gray-500 text-sm mt-1">Browse and search the demo job database</p>
      </div>

      {/* Search bar */}
      <Card className="mb-6 p-4">
        <div className="grid md:grid-cols-4 gap-3">
          <div className="relative md:col-span-2">
            <Search className="absolute left-3 top-2.5 h-4 w-4 text-gray-400" />
            <input
              value={query}
              onChange={e => setQuery(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && search(1)}
              placeholder="Job title, skill, or company..."
              className="w-full pl-9 pr-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none"
            />
          </div>
          <input
            value={location}
            onChange={e => setLocation(e.target.value)}
            placeholder="Location"
            className="px-3 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 outline-none"
          />
          <div className="flex gap-2">
            <select
              value={expLevel}
              onChange={e => setExpLevel(e.target.value)}
              className="flex-1 px-2 py-2 border border-gray-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 outline-none"
            >
              <option value="">All levels</option>
              <option value="intern">Intern</option>
              <option value="junior">Junior</option>
              <option value="mid">Mid</option>
              <option value="senior">Senior</option>
            </select>
            <Button onClick={() => search(1)} loading={loading} size="sm">
              <Search className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </Card>

      {error && <Alert type="error" message={error} className="mb-4" />}

      {result && (
        <p className="text-sm text-gray-500 mb-4">{result.total} jobs found</p>
      )}

      {/* Show spinner on first load; show overlay on subsequent searches */}
      {loading && !result ? (
        <div className="flex justify-center py-16">
          <div className="animate-spin h-8 w-8 border-b-2 border-blue-700 rounded-full" />
        </div>
      ) : (
        <div className={`space-y-3 relative transition-opacity ${loading ? 'opacity-50 pointer-events-none' : ''}`}>
          {loading && (
            <div className="absolute inset-0 flex items-center justify-center z-10">
              <div className="animate-spin h-6 w-6 border-b-2 border-blue-700 rounded-full" />
            </div>
          )}
          {result?.jobs.map(job => (
            <JobListCard key={job.id} job={job} candidateId={candidateId} />
          ))}
          {result?.jobs.length === 0 && (
            <div className="text-center py-16 text-gray-500">
              <Briefcase className="h-10 w-10 mx-auto mb-3 text-gray-300" />
              <p>No jobs found. Try different search terms.</p>
            </div>
          )}
        </div>
      )}

      {/* Pagination */}
      {result && result.total_pages > 1 && (
        <div className="flex justify-center gap-2 mt-8">
          <Button variant="secondary" size="sm" disabled={page <= 1} onClick={() => search(page - 1)}>
            Previous
          </Button>
          <span className="px-3 py-1.5 text-sm text-gray-600">
            {page} / {result.total_pages}
          </span>
          <Button variant="secondary" size="sm" disabled={page >= result.total_pages} onClick={() => search(page + 1)}>
            Next
          </Button>
        </div>
      )}
    </div>
  );
}

function JobListCard({ job, candidateId }: { job: Job; candidateId: number | null }) {
  return (
    <Card hover className="p-4">
      <div className="flex justify-between items-start gap-4">
        <div className="flex-1 min-w-0">
          <h3 className="font-semibold text-gray-900">{job.title}</h3>
          <p className="text-sm text-gray-600">{job.company}</p>
          <div className="flex flex-wrap gap-2 mt-2 text-xs text-gray-500">
            <span className="flex items-center gap-1"><MapPin className="h-3 w-3" />{job.location}</span>
            <span className="flex items-center gap-1"><Briefcase className="h-3 w-3" />{experienceLabel(job.experience_level)}</span>
            <Badge variant="gray" size="sm">{employmentLabel(job.employment_type)}</Badge>
          </div>
          <div className="flex flex-wrap gap-1 mt-2">
            {job.required_skills.slice(0, 5).map(s => (
              <Badge key={s} variant="blue" size="sm">{s}</Badge>
            ))}
            {job.required_skills.length > 5 && (
              <Badge variant="gray" size="sm">+{job.required_skills.length - 5}</Badge>
            )}
          </div>
        </div>
        <Link
          to={`/jobs/${job.id}${candidateId ? `?candidate=${candidateId}` : ''}`}
          className="flex items-center gap-1 text-xs text-blue-700 hover:underline whitespace-nowrap"
        >
          View <ChevronRight className="h-3 w-3" />
        </Link>
      </div>
    </Card>
  );
}
