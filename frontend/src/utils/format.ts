/** Utility formatting helpers */

export function formatScore(score: number): string {
  return `${Math.round(score)}%`;
}

export function scoreColor(score: number): string {
  if (score >= 70) return 'text-green-600';
  if (score >= 45) return 'text-yellow-600';
  return 'text-red-500';
}

export function scoreBadgeColor(score: number): string {
  if (score >= 70) return 'bg-green-100 text-green-700';
  if (score >= 45) return 'bg-yellow-100 text-yellow-700';
  return 'bg-red-100 text-red-600';
}

export function experienceLabel(level: string): string {
  const map: Record<string, string> = {
    intern: 'Internship',
    junior: 'Junior',
    mid: 'Mid-Level',
    senior: 'Senior',
  };
  return map[level] ?? level;
}

export function employmentLabel(type: string): string {
  const map: Record<string, string> = {
    'full-time': 'Full-time',
    'part-time': 'Part-time',
    internship: 'Internship',
    contract: 'Contract',
    remote: 'Remote',
  };
  return map[type] ?? type;
}

export function timeAgo(isoDate: string): string {
  const diff = Date.now() - new Date(isoDate).getTime();
  const days = Math.floor(diff / 86_400_000);
  if (days === 0) return 'Today';
  if (days === 1) return 'Yesterday';
  if (days < 30) return `${days} days ago`;
  const months = Math.floor(days / 30);
  return `${months} month${months > 1 ? 's' : ''} ago`;
}
