"use client";

import { FileText } from 'lucide-react';

/**
 * A card component to display the AI-generated summary of a PR review.
 * @param {object} props - The component props.
 * @param {string} props.summary - The summary text.
 */
const SummaryCard = ({ summary }) => {
  console.log("SummaryCard: Rendering with summary text.");

  return (
    <div className="card bg-base-200 shadow-xl border border-base-300/50 h-full transition-all duration-300 hover:shadow-2xl hover:border-primary/30">
      <div className="card-body">
        <div className="card-title flex items-center gap-3 text-base-content/80">
          <FileText className="w-6 h-6 text-primary" />
          <h2 className="text-xl font-bold">AI Summary</h2>
        </div>
        <p className="text-base-content/90 leading-relaxed mt-4 whitespace-pre-wrap">
          {summary}
        </p>
      </div>
    </div>
  );
};

export default SummaryCard;