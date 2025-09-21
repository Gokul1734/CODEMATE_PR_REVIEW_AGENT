"use client";

import { useState } from 'react';
import { apiService } from '@/lib/api';
import { useAnalysisPolling } from '@/hooks/useAnalysisPolling';
import { X, GitPullRequest, Loader, CheckCircle, XCircle, Zap } from 'lucide-react';

const AnalyzeModal = ({ isOpen, onClose, onAnalysisComplete }) => {
  const [formData, setFormData] = useState({
    serverType: 'github',
    repoOwner: '',
    repoName: '',
    prNumber: '',
    aiEnabled: false
  });
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [analysisJobId, setAnalysisJobId] = useState(null);
  const [error, setError] = useState(null);

  const { status, startPolling } = useAnalysisPolling(
    analysisJobId,
    (completedStatus) => {
      console.log('Analysis completed:', completedStatus);
      onAnalysisComplete?.();
      handleClose();
    },
    (errorMessage) => {
      console.error('Analysis failed:', errorMessage);
      setError(errorMessage);
      setIsSubmitting(false);
    }
  );

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setIsSubmitting(true);

    try {
      const response = await apiService.analyzepr(
        formData.serverType,
        formData.repoOwner,
        formData.repoName,
        parseInt(formData.prNumber),
        formData.aiEnabled
      );

      console.log('Analysis started:', response);
      setAnalysisJobId(response.job_id);
      startPolling();
    } catch (err) {
      console.error('Failed to start analysis:', err);
      setError(err.message || 'Failed to start analysis');
      setIsSubmitting(false);
    }
  };

  const handleClose = () => {
    if (!isSubmitting) {
      setFormData({
        serverType: 'github',
        repoOwner: '',
        repoName: '',
        prNumber: '',
        aiEnabled: false
      });
      setError(null);
      setAnalysisJobId(null);
      onClose();
    }
  };

  const handleInputChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  if (!isOpen) return null;

  return (
    <div className="modal modal-open">
      <div className="modal-box w-11/12 max-w-2xl">
        <div className="flex items-center justify-between mb-6">
          <h3 className="font-bold text-lg flex items-center gap-2">
            <GitPullRequest className="w-6 h-6 text-primary" />
            Analyze Pull Request
          </h3>
          <button 
            className="btn btn-sm btn-circle btn-ghost"
            onClick={handleClose}
            disabled={isSubmitting}
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {error && (
          <div className="alert alert-error mb-4">
            <XCircle className="w-5 h-5" />
            <span>{error}</span>
          </div>
        )}

        {status && (
          <div className="mb-4 p-4 bg-base-200 rounded-lg">
            <div className="flex items-center gap-3 mb-2">
              {status.status === 'analyzing' && <Loader className="w-5 h-5 animate-spin text-primary" />}
              {status.status === 'completed' && <CheckCircle className="w-5 h-5 text-success" />}
              {status.status === 'failed' && <XCircle className="w-5 h-5 text-error" />}
              <span className="font-semibold">
                {status.status === 'pending' && 'Queued'}
                {status.status === 'analyzing' && 'Analyzing'}
                {status.status === 'completed' && 'Completed'}
                {status.status === 'failed' && 'Failed'}
              </span>
            </div>
            <div className="text-sm text-base-content/70 mb-2">{status.message}</div>
            <div className="w-full bg-base-300 rounded-full h-2">
              <div 
                className="bg-primary h-2 rounded-full transition-all duration-300"
                style={{ width: `${status.progress}%` }}
              ></div>
            </div>
            <div className="text-xs text-base-content/50 mt-1">
              {status.progress}% complete
            </div>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="form-control">
            <label className="label">
              <span className="label-text font-medium">Git Server</span>
            </label>
            <select
              name="serverType"
              value={formData.serverType}
              onChange={handleInputChange}
              className="select select-bordered w-full"
              disabled={isSubmitting}
            >
              <option value="github">GitHub</option>
              <option value="gitlab">GitLab</option>
              <option value="bitbucket">Bitbucket</option>
            </select>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="form-control">
              <label className="label">
                <span className="label-text font-medium">Repository Owner</span>
              </label>
              <input
                type="text"
                name="repoOwner"
                value={formData.repoOwner}
                onChange={handleInputChange}
                placeholder="e.g., microsoft"
                className="input input-bordered w-full"
                required
                disabled={isSubmitting}
              />
            </div>

            <div className="form-control">
              <label className="label">
                <span className="label-text font-medium">Repository Name</span>
              </label>
              <input
                type="text"
                name="repoName"
                value={formData.repoName}
                onChange={handleInputChange}
                placeholder="e.g., vscode"
                className="input input-bordered w-full"
                required
                disabled={isSubmitting}
              />
            </div>
          </div>

          <div className="form-control">
            <label className="label">
              <span className="label-text font-medium">PR Number</span>
            </label>
            <input
              type="number"
              name="prNumber"
              value={formData.prNumber}
              onChange={handleInputChange}
              placeholder="e.g., 12345"
              className="input input-bordered w-full"
              required
              min="1"
              disabled={isSubmitting}
            />
          </div>

          <div className="form-control">
            <label className="cursor-pointer label">
              <span className="label-text font-medium flex items-center gap-2">
                <Zap className="w-4 h-4 text-warning" />
                Enable AI-powered suggestions
              </span>
              <input
                type="checkbox"
                name="aiEnabled"
                checked={formData.aiEnabled}
                onChange={handleInputChange}
                className="checkbox checkbox-primary"
                disabled={isSubmitting}
              />
            </label>
            <div className="label">
              <span className="label-text-alt text-base-content/60">
                Uses OpenAI/Anthropic to generate intelligent code improvement suggestions
              </span>
            </div>
          </div>

          <div className="modal-action">
            <button
              type="button"
              className="btn btn-ghost"
              onClick={handleClose}
              disabled={isSubmitting}
            >
              Cancel
            </button>
            <button
              type="submit"
              className={`btn btn-primary ${isSubmitting ? 'loading' : ''}`}
              disabled={isSubmitting || !formData.repoOwner || !formData.repoName || !formData.prNumber}
            >
              {isSubmitting ? 'Starting Analysis...' : 'Start Analysis'}
            </button>
          </div>
        </form>
      </div>
      <div className="modal-backdrop" onClick={handleClose}></div>
    </div>
  );
};

export default AnalyzeModal;
