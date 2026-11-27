import React from 'react';
import { Link } from 'react-router-dom';
import {
  Sparkles,
  Brain,
  Target,
  TrendingUp,
  Search,
  Upload,
  CheckCircle,
  ArrowRight,
  Zap,
} from 'lucide-react';
import { Button } from '../components/ui/Button';
import { Badge } from '../components/ui/Badge';

const FEATURES = [
  {
    icon: Brain,
    title: 'Smart Resume Analysis',
    description: 'AI extracts skills, experience, and qualifications from your PDF resume using Google Gemini.',
    color: 'text-violet-600',
    bg: 'bg-violet-50',
  },
  {
    icon: Search,
    title: 'Semantic Job Matching',
    description: 'FAISS vector search finds relevant jobs by understanding the meaning of your profile, not just keywords.',
    color: 'text-blue-600',
    bg: 'bg-blue-50',
  },
  {
    icon: Target,
    title: 'AI Skill Gap Detection',
    description: 'Compare your skills against job requirements and get a precise breakdown of what you are missing.',
    color: 'text-green-600',
    bg: 'bg-green-50',
  },
  {
    icon: TrendingUp,
    title: 'Personalized Recommendations',
    description: 'Ranked job recommendations with transparent scoring: semantic similarity + skill coverage.',
    color: 'text-orange-600',
    bg: 'bg-orange-50',
  },
];

const STEPS = [
  { step: '01', title: 'Upload your resume', desc: 'Drag and drop your PDF resume into the analyzer.' },
  { step: '02', title: 'AI analyzes your profile', desc: 'Gemini extracts skills, experience, and qualifications.' },
  { step: '03', title: 'Discover relevant jobs', desc: 'Semantic search surfaces the best-matched opportunities.' },
  { step: '04', title: 'Improve your career fit', desc: 'Understand gaps and get actionable improvement suggestions.' },
];

export function LandingPage() {
  return (
    <div className="min-h-screen bg-white font-sans">
      {/* Navbar */}
      <header className="sticky top-0 z-50 bg-white/80 backdrop-blur border-b border-gray-100">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-navy-700 to-violet-500 flex items-center justify-center">
              <Sparkles className="h-4 w-4 text-white" />
            </div>
            <span className="font-bold text-gray-900">MiniHire AI</span>
          </div>
          <nav className="hidden md:flex items-center gap-6 text-sm text-gray-600">
            <a href="#features" className="hover:text-gray-900 transition-colors">Features</a>
            <a href="#how-it-works" className="hover:text-gray-900 transition-colors">How it works</a>
            <Link to="/dashboard" className="hover:text-gray-900 transition-colors">Dashboard</Link>
          </nav>
          <Link to="/resume/upload">
            <Button size="sm">
              Get Started <ArrowRight className="h-4 w-4" />
            </Button>
          </Link>
        </div>
      </header>

      {/* Hero */}
      <section className="max-w-7xl mx-auto px-6 pt-20 pb-16 text-center">
        <Badge variant="violet" size="md" className="mb-6">
          <Zap className="h-3 w-3 mr-1" />
          Powered by Gemini AI + Sentence Transformers + FAISS
        </Badge>
        <h1 className="text-5xl md:text-6xl font-bold text-gray-900 leading-tight mb-6">
          Your Skills.{' '}
          <span className="text-transparent bg-clip-text bg-gradient-to-r from-navy-700 to-violet-500">
            Your Next Opportunity.
          </span>
        </h1>
        <p className="text-xl text-gray-600 max-w-2xl mx-auto mb-10">
          Turn your resume into personalized career opportunities with AI-powered job matching.
          Real embeddings. Real semantic search. No fake percentages.
        </p>
        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <Link to="/resume/upload">
            <Button size="lg">
              <Upload className="h-5 w-5" />
              Analyze My Resume
            </Button>
          </Link>
          <a href="#features">
            <Button size="lg" variant="secondary">
              Explore Features
            </Button>
          </a>
        </div>

        {/* Hero mockup */}
        <div className="mt-16 relative">
          <div className="bg-gray-50 rounded-2xl border border-gray-200 p-6 max-w-4xl mx-auto shadow-card">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
              {[
                { label: 'Match Score', value: '84%', color: 'text-green-600' },
                { label: 'Jobs Analyzed', value: '20', color: 'text-blue-600' },
                { label: 'Skills Found', value: '18', color: 'text-violet-600' },
                { label: 'Skill Gaps', value: '4', color: 'text-orange-600' },
              ].map(({ label, value, color }) => (
                <div key={label} className="bg-white rounded-xl border border-gray-200 p-4 text-center">
                  <p className={`text-2xl font-bold ${color}`}>{value}</p>
                  <p className="text-xs text-gray-500 mt-1">{label}</p>
                </div>
              ))}
            </div>
            <div className="bg-white rounded-xl border border-gray-200 p-4">
              <p className="text-xs font-semibold text-gray-500 mb-3">TOP JOB MATCHES</p>
              {[
                { title: 'LLM Engineer Intern', company: 'Promptwise AI', score: 84 },
                { title: 'Generative AI Engineer', company: 'Synthara AI', score: 78 },
                { title: 'NLP/LLM Intern', company: 'TextMind AI', score: 71 },
              ].map(job => (
                <div key={job.title} className="flex items-center justify-between py-2 border-b last:border-0 border-gray-50">
                  <div>
                    <p className="text-sm font-medium text-gray-900">{job.title}</p>
                    <p className="text-xs text-gray-500">{job.company}</p>
                  </div>
                  <span className={`text-sm font-bold ${job.score >= 70 ? 'text-green-600' : 'text-yellow-600'}`}>
                    {job.score}%
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="bg-gray-50 py-20">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center mb-14">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">Built with real AI, not smoke and mirrors</h2>
            <p className="text-gray-600 max-w-xl mx-auto">
              Every feature uses actual machine learning — vector embeddings, semantic search,
              and structured LLM outputs.
            </p>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {FEATURES.map(({ icon: Icon, title, description, color, bg }) => (
              <div key={title} className="bg-white rounded-xl border border-gray-200 p-6 shadow-card">
                <div className={`w-10 h-10 rounded-lg ${bg} flex items-center justify-center mb-4`}>
                  <Icon className={`h-5 w-5 ${color}`} />
                </div>
                <h3 className="font-semibold text-gray-900 mb-2">{title}</h3>
                <p className="text-sm text-gray-600 leading-relaxed">{description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How it works */}
      <section id="how-it-works" className="py-20">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center mb-14">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">How it works</h2>
            <p className="text-gray-600">From PDF to personalized recommendations in minutes.</p>
          </div>
          <div className="grid md:grid-cols-4 gap-8">
            {STEPS.map(({ step, title, desc }, i) => (
              <div key={step} className="relative text-center">
                {i < STEPS.length - 1 && (
                  <div className="hidden md:block absolute top-6 left-1/2 w-full h-px bg-gray-200" />
                )}
                <div className="relative inline-flex items-center justify-center w-12 h-12 rounded-full bg-navy-700 text-white font-bold text-sm mb-4">
                  {step}
                </div>
                <h3 className="font-semibold text-gray-900 mb-2">{title}</h3>
                <p className="text-sm text-gray-600">{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="bg-gradient-to-r from-navy-700 to-violet-600 py-16">
        <div className="max-w-2xl mx-auto text-center px-6">
          <h2 className="text-3xl font-bold text-white mb-4">Ready to find your next opportunity?</h2>
          <p className="text-blue-100 mb-8">Upload your resume and get AI-powered job recommendations in seconds.</p>
          <Link to="/resume/upload">
            <Button size="lg" variant="secondary">
              <Upload className="h-5 w-5" />
              Start for free
            </Button>
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-gray-200 py-8">
        <div className="max-w-7xl mx-auto px-6 flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded bg-gradient-to-br from-navy-700 to-violet-500 flex items-center justify-center">
              <Sparkles className="h-3 w-3 text-white" />
            </div>
            <span className="text-sm font-semibold text-gray-700">MiniHire AI</span>
          </div>
          <p className="text-sm text-gray-500">
            Demo project — job data is fictional. Match scores are estimates, not hiring probabilities.
          </p>
          <div className="flex gap-4 text-sm text-gray-500">
            <Link to="/dashboard" className="hover:text-gray-700">Dashboard</Link>
            <Link to="/resume/upload" className="hover:text-gray-700">Upload Resume</Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
