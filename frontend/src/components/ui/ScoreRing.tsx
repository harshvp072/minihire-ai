import React from 'react';
import clsx from 'clsx';

interface ScoreRingProps {
  score: number;
  size?: 'sm' | 'md' | 'lg';
  label?: string;
}

export function ScoreRing({ score, size = 'md', label }: ScoreRingProps) {
  const configs = {
    sm: { r: 20, cx: 24, cy: 24, sw: 4, dim: 48, fontSize: 'text-xs' },
    md: { r: 32, cx: 40, cy: 40, sw: 6, dim: 80, fontSize: 'text-sm' },
    lg: { r: 44, cx: 52, cy: 52, sw: 8, dim: 104, fontSize: 'text-base' },
  };
  const { r, cx, cy, sw, dim, fontSize } = configs[size];
  const circumference = 2 * Math.PI * r;
  const offset = circumference - (score / 100) * circumference;

  const color =
    score >= 70 ? '#16a34a' :
    score >= 45 ? '#d97706' :
    '#dc2626';

  return (
    <div className="flex flex-col items-center gap-1">
      <div style={{ width: dim, height: dim }} className="relative">
        <svg width={dim} height={dim} className="rotate-[-90deg]">
          <circle cx={cx} cy={cy} r={r} fill="none" stroke="#e5e7eb" strokeWidth={sw} />
          <circle
            cx={cx} cy={cy} r={r} fill="none"
            stroke={color} strokeWidth={sw}
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            style={{ transition: 'stroke-dashoffset 0.5s ease' }}
          />
        </svg>
        <div className="absolute inset-0 flex items-center justify-center">
          <span className={clsx('font-bold', fontSize)} style={{ color }}>
            {Math.round(score)}%
          </span>
        </div>
      </div>
      {label && <span className="text-xs text-gray-500">{label}</span>}
    </div>
  );
}
