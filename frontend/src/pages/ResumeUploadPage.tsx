import React, { useCallback, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Upload, FileText, AlertCircle, CheckCircle, X } from 'lucide-react';
import clsx from 'clsx';
import { Button } from '../components/ui/Button';
import { Alert } from '../components/ui/Alert';
import { Card } from '../components/ui/Card';
import { api } from '../services/api';

interface PageProps {
  onCandidateCreated: (id: number) => void;
}

const MAX_MB = 5;

export function ResumeUploadPage({ onCandidateCreated }: PageProps) {
  const navigate = useNavigate();
  const [file, setFile] = useState<File | null>(null);
  const [dragging, setDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  const validateFile = (f: File): string | null => {
    if (!f.name.toLowerCase().endsWith('.pdf')) return 'Only PDF files are accepted.';
    if (f.size === 0) return 'The selected file is empty.';
    if (f.size > MAX_MB * 1024 * 1024) return `File exceeds the ${MAX_MB} MB size limit.`;
    return null;
  };

  const handleFile = (f: File) => {
    const err = validateFile(f);
    if (err) { setError(err); return; }
    setError(null);
    setFile(f);
  };

  const onDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragging(false);
    const f = e.dataTransfer.files[0];
    if (f) handleFile(f);
  }, []);

  const onInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (f) handleFile(f);
  };

  const handleUpload = async () => {
    if (!file) return;
    setUploading(true);
    setError(null);
    setProgress(10);

    // Simulate progress steps
    const timer1 = setTimeout(() => setProgress(40), 1500);
    const timer2 = setTimeout(() => setProgress(70), 3000);

    try {
      const result = await api.uploadResume(file);
      setProgress(100);
      setSuccess(true);
      onCandidateCreated(result.candidate_id);
      setTimeout(() => navigate('/resume/analysis'), 1000);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Upload failed. Please try again.';
      // Try to extract backend detail
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const detail = (err as any)?.response?.data?.detail;
      setError(detail || msg);
    } finally {
      clearTimeout(timer1);
      clearTimeout(timer2);
      setUploading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto px-6 py-12">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">Upload Your Resume</h1>
        <p className="text-gray-600">Upload a text-based PDF resume to get AI-powered job recommendations.</p>
      </div>

      {error && (
        <Alert
          type="error"
          title="Upload failed"
          message={error}
          onClose={() => setError(null)}
        />
      )}

      {success && (
        <Alert
          type="success"
          message="Resume uploaded and analyzed. Redirecting to your profile..."
        />
      )}

      <Card className="mt-6">
        {/* Drop zone */}
        <div
          onDragOver={e => { e.preventDefault(); setDragging(true); }}
          onDragLeave={() => setDragging(false)}
          onDrop={onDrop}
          className={clsx(
            'border-2 border-dashed rounded-xl p-10 flex flex-col items-center justify-center gap-4 transition-colors cursor-pointer',
            dragging ? 'border-navy-500 bg-navy-50' : 'border-gray-300 hover:border-gray-400'
          )}
          onClick={() => document.getElementById('resume-input')?.click()}
        >
          <div className="w-14 h-14 rounded-full bg-gray-100 flex items-center justify-center">
            <Upload className="h-7 w-7 text-gray-400" />
          </div>
          <div className="text-center">
            <p className="font-medium text-gray-700">Drag and drop your resume here</p>
            <p className="text-sm text-gray-500 mt-1">or click to browse files</p>
          </div>
          <p className="text-xs text-gray-400">PDF only · Max {MAX_MB} MB · Text-based (not scanned)</p>
          <input
            id="resume-input"
            type="file"
            accept=".pdf,application/pdf"
            className="hidden"
            onChange={onInputChange}
          />
        </div>

        {/* Selected file info */}
        {file && !success && (
          <div className="mt-4 flex items-center gap-3 p-3 bg-gray-50 rounded-lg border border-gray-200">
            <FileText className="h-5 w-5 text-blue-500 flex-shrink-0" />
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-gray-900 truncate">{file.name}</p>
              <p className="text-xs text-gray-500">{(file.size / 1024).toFixed(1)} KB</p>
            </div>
            <button
              onClick={() => setFile(null)}
              className="text-gray-400 hover:text-gray-600"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        )}

        {/* Upload progress */}
        {uploading && (
          <div className="mt-4">
            <div className="flex justify-between text-xs text-gray-500 mb-1">
              <span>Processing resume...</span>
              <span>{progress}%</span>
            </div>
            <div className="h-1.5 bg-gray-200 rounded-full overflow-hidden">
              <div
                className="h-full bg-navy-700 rounded-full transition-all duration-500"
                style={{ width: `${progress}%` }}
              />
            </div>
            <p className="text-xs text-gray-400 mt-2">
              {progress < 40 ? 'Extracting text from PDF...' :
               progress < 70 ? 'Analyzing with Gemini AI...' :
               'Generating embeddings...'}
            </p>
          </div>
        )}

        {/* Upload button */}
        <div className="mt-6 flex justify-end">
          <Button
            onClick={handleUpload}
            disabled={!file || uploading || success}
            loading={uploading}
            size="lg"
          >
            {uploading ? 'Analyzing...' : 'Upload & Analyze'}
          </Button>
        </div>

        {/* Notes */}
        <div className="mt-4 space-y-1">
          {[
            'Resume must be a text-based PDF (not scanned/image-only)',
            'Maximum file size: 5 MB',
            'Your resume is processed securely and not shared with third parties',
          ].map(note => (
            <div key={note} className="flex items-start gap-2 text-xs text-gray-500">
              <CheckCircle className="h-3.5 w-3.5 text-green-500 mt-0.5 flex-shrink-0" />
              <span>{note}</span>
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}
