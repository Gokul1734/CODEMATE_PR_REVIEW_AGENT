"use client";

import { useState, useEffect } from 'react';
import { apiService } from '@/lib/api';

/**
 * Custom hook for polling analysis status
 * @param {string} jobId - The analysis job ID
 * @param {function} onComplete - Callback when analysis completes
 * @param {function} onError - Callback when analysis fails
 * @param {number} interval - Polling interval in milliseconds (default: 2000)
 */
export function useAnalysisPolling(jobId, onComplete, onError, interval = 2000) {
  const [status, setStatus] = useState(null);
  const [isPolling, setIsPolling] = useState(false);

  useEffect(() => {
    if (!jobId || !isPolling) return;

    const poll = async () => {
      try {
        const statusData = await apiService.getAnalysisStatus(jobId);
        setStatus(statusData);

        if (statusData.status === 'completed') {
          setIsPolling(false);
          onComplete?.(statusData);
        } else if (statusData.status === 'failed') {
          setIsPolling(false);
          onError?.(statusData.message);
        }
      } catch (error) {
        setIsPolling(false);
        onError?.(error.message);
      }
    };

    const intervalId = setInterval(poll, interval);
    
    // Initial poll
    poll();

    return () => clearInterval(intervalId);
  }, [jobId, isPolling, onComplete, onError, interval]);

  return {
    status,
    startPolling: () => setIsPolling(true),
    stopPolling: () => setIsPolling(false),
    isPolling,
  };
}

export default useAnalysisPolling;
