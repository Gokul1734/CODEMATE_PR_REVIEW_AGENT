"use client";

import Link from 'next/link';
import { Eye } from 'lucide-react';

/**
 * A table component to display a list of PR reviews.
 * @param {object} props - The component props.
 * @param {Array<object>} props.reviews - An array of review objects.
 */
const ReviewsTable = ({ reviews }) => {
  console.log("Rendering ReviewsTable with reviews:", reviews);

  const getScoreBadgeClass = (score) => {
    if (score > 8) return 'badge-success';
    if (score >= 5 && score <= 8) return 'badge-warning';
    return 'badge-error';
  };

  const getStatusBadgeClass = (status) => {
    switch (status) {
      case 'Approved':
        return 'badge-success';
      case 'Changes Requested':
        return 'badge-error';
      case 'Pending':
        return 'badge-info';
      default:
        return 'badge-ghost';
    }
  };

  return (
    <div className="overflow-x-auto bg-base-200 rounded-2xl shadow-lg border border-base-300/50">
      <table className="table w-full">
        <thead className="text-base-content/80">
          <tr>
            <th className="p-4 bg-base-300/50 rounded-tl-2xl">Repository</th>
            <th className="p-4 bg-base-300/50">PR Title</th>
            <th className="p-4 bg-base-300/50">Author</th>
            <th className="p-4 bg-base-300/50 text-center">Score</th>
            <th className="p-4 bg-base-300/50 text-center">Status</th>
            <th className="p-4 bg-base-300/50 rounded-tr-2xl"></th>
          </tr>
        </thead>
        <tbody>
          {reviews && reviews.map((review, index) => (
            <tr key={review.id} className="hover:bg-base-300/40 transition-colors duration-200">
              <td className="p-4 font-mono text-sm">{review.repository}</td>
              <td className="p-4 max-w-xs truncate" title={review.prTitle}>{review.prTitle}</td>
              <td className="p-4">{review.author}</td>
              <td className="p-4 text-center">
                <div className={`badge ${getScoreBadgeClass(review.score)} font-bold p-3 text-base-content/90`}>
                  {review.score.toFixed(1)}
                </div>
              </td>
              <td className="p-4 text-center">
                <div className={`badge ${getStatusBadgeClass(review.status)} p-3 font-medium`}>
                  {review.status}
                </div>
              </td>
              <td className="p-4 text-right">
                <Link href={`/review/${review.id}`} className="btn btn-ghost btn-sm btn-square hover:bg-primary/20" aria-label="View Details">
                   <Eye className="w-5 h-5 text-primary" />
                </Link>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {(!reviews || reviews.length === 0) && (
        <div className="text-center p-8 text-base-content/60 rounded-b-2xl">
          No reviews found.
        </div>
      )}
    </div>
  );
};

export default ReviewsTable;