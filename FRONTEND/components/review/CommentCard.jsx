"use client";

import { Bug, Lightbulb, Shield, FileCode } from 'lucide-react';

/**
 * A card component to display an individual comment from a PR review.
 * @param {object} props - The component props.
 * @param {object} props.comment - The comment object.
 * @param {string} props.comment.type - The type of comment ('Bug', 'Suggestion', 'Security').
 * @param {string} props.comment.file - The file path.
 * @param {number} props.comment.line - The line number.
 * @param {string} props.comment.commentText - The text of the comment.
 */
const CommentCard = ({ comment }) => {
  console.log("CommentCard: Rendering with comment:", comment);

  const commentMeta = {
    Bug: {
      icon: <Bug className="w-5 h-5" />,
      badgeClass: 'badge-error',
      alertClass: 'alert-error',
      title: 'Bug Detected'
    },
    Suggestion: {
      icon: <Lightbulb className="w-5 h-5" />,
      badgeClass: 'badge-info',
      alertClass: 'alert-info',
      title: 'Suggestion'
    },
    Security: {
      icon: <Shield className="w-5 h-5" />,
      badgeClass: 'badge-warning',
      alertClass: 'alert-warning',
      title: 'Security Concern'
    },
  };

  // Fallback to 'Suggestion' if type is unknown
  const meta = commentMeta[comment.type] || commentMeta.Suggestion;

  return (
    <div className={`alert ${meta.alertClass} shadow-lg flex-col items-start gap-4 p-5 rounded-2xl border border-black/10`}>
      <div className="flex justify-between w-full items-center flex-wrap gap-2">
        <div className="flex items-center gap-3">
          <span className="p-2 bg-black/10 rounded-full">{meta.icon}</span>
          <h3 className="font-bold text-lg">{meta.title}</h3>
        </div>
        <div className={`badge ${meta.badgeClass} font-semibold`}>{comment.type}</div>
      </div>

      <div className="flex items-center gap-2 text-sm font-mono bg-black/10 px-3 py-1 rounded-md text-base-content/80">
        <FileCode className="w-4 h-4 flex-shrink-0" />
        <span className="truncate">{comment.file}:{comment.line}</span>
      </div>

      <div className="w-full mt-2">
        <pre className="bg-base-100/50 p-4 rounded-lg overflow-x-auto text-sm text-content-base">
          <code className="whitespace-pre-wrap break-words font-mono">
            {comment.commentText}
          </code>
        </pre>
      </div>
    </div>
  );
};

export default CommentCard;