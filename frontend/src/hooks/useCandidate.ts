/**
 * Global candidate session hook.
 * Persists candidate_id to localStorage so it survives page refresh.
 */
import { useState, useCallback } from 'react';

const STORAGE_KEY = 'minihire_candidate_id';

export function useCandidate() {
  const [candidateId, setCandidateIdState] = useState<number | null>(() => {
    const stored = localStorage.getItem(STORAGE_KEY);
    return stored ? parseInt(stored, 10) : null;
  });

  const setCandidateId = useCallback((id: number | null) => {
    if (id === null) {
      localStorage.removeItem(STORAGE_KEY);
    } else {
      localStorage.setItem(STORAGE_KEY, String(id));
    }
    setCandidateIdState(id);
  }, []);

  const clearCandidate = useCallback(() => {
    setCandidateId(null);
  }, [setCandidateId]);

  return { candidateId, setCandidateId, clearCandidate };
}
