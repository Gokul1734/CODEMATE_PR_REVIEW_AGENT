"use client";

import { useState, useEffect } from 'react';
import { useParams } from 'next/navigation';
import Link from 'next/link';
import dataService from '@/lib/dataService';
import ScoreCard from '@/components/review/ScoreCard';
import SummaryCard from '@/components/review/SummaryCard';
import CommentCard from '@/components/review/CommentCard';
import { ArrowLeft, AlertTriangle, MessageSquare, FileCode } from 'lucide-react';

const ReviewDetailSkeleton = () => (
  <div className="p-4 md:p-8 max-w-7xl mx-auto animate-pulse">
    <div className="skeleton h-8 w-48 mb-8 rounded-lg"></div>
    <div className="skeleton h-12 w-3/4 mb-2 rounded-lg"></div>
    <div className="skeleton h-6 w-1/2 mb-8 rounded-lg"></div>
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 mb-8">
      <div className="lg:col-span-1 skeleton h-72 rounded-2xl"></div>
      <div className="lg:col-span-2 skeleton h-72 rounded-2xl"></div>
    </div>
    <div className="skeleton h-10 w-64 mb-6 rounded-lg"></div>
    <div className="space-y-6">
      <div className="skeleton h-40 rounded-2xl"></div>
      <div className="skeleton h-40 rounded-2xl"></div>
    </div>
  </div>
);

const ReviewDetailPage = () => {
  const params = useParams();
  const { id } = params;

  const [review, setReview] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!id) {
      setLoading(false);
      setError("No review ID provided.");
      return;
    };

    console.log(`ReviewDetail: useEffect triggered. Fetching data for review ID: ${id}`);
    setLoading(true);
    setError(null);
    setReview(null);

    // Fetch review data
    const fetchReview = async () => {
      try {
        const reviewData = await dataService.getReviewDetails(id);
        console.log("ReviewDetail: Review found.", reviewData);
        setReview(reviewData);
      } catch (error) {
        console.error(`ReviewDetail: Review with ID ${id} not found.`, error);
        setError("Review not found. It might have been deleted or the link is incorrect.");
      } finally {
        setLoading(false);
        console.log("ReviewDetail: Loading complete.");
      }
    };

    fetchReview();
  }, [id]);

  if (loading) {
    return <ReviewDetailSkeleton />;
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] text-center p-4">
        <div role="alert" className="alert alert-error shadow-lg max-w-lg bg-red-500/10 border border-red-500/20 text-red-500">
          <AlertTriangle className="w-8 h-8" />
          <div>
            <h3 className="font-bold text-xl">An Error Occurred</h3>
            <div className="text-md">{error}</div>
          </div>
        </div>
        <Link href="/" className="btn btn-primary mt-8">
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Dashboard
        </Link>
      </div>
    );
  }

  if (!review) {
    // This case handles the brief moment after loading and before review is set, or if something unexpected happens.
    return null;
  }

  return (
    <div className="p-4 md:p-8 max-w-7xl mx-auto space-y-8">
      <div className="animate-fade-in">
        <Link href="/" className="btn btn-ghost text-base-content/80 hover:bg-base-300/50 transition-all duration-200">
          <ArrowLeft className="w-4 h-4 mr-2" />
          Back to Dashboard
        </Link>
      </div>

      <header className="animate-fade-in-down" style={{ animationDelay: '100ms' }}>
        <h1 className="text-3xl md:text-4xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-primary to-secondary mb-2">
          {review.pr_title}
        </h1>
        <p className="text-base-content/60 font-mono text-sm md:text-base">
          PR #{review.pr_number} in <span className="font-semibold text-base-content/80">{review.repository}</span>
        </p>
      </header>

      <main className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-1 animate-fade-in-right" style={{ animationDelay: '200ms' }}>
          <ScoreCard score={review.score} />
        </div>
        <div className="lg:col-span-2 animate-fade-in-left" style={{ animationDelay: '300ms' }}>
          <SummaryCard summary={review.summary} />
        </div>
      </main>

      <section className="animate-fade-in-up" style={{ animationDelay: '400ms' }}>
        <h2 className="text-2xl md:text-3xl font-bold text-base-content mb-6 flex items-center gap-3">
          <MessageSquare className="w-7 h-7 text-secondary" />
          Detailed Feedback
        </h2>
        <div className="space-y-6">
          {review.comments && review.comments.length > 0 ? (
            review.comments.map((comment, index) => (
              <div key={index} className="animate-fade-in-up" style={{ animationDelay: `${500 + index * 100}ms` }}>
                <CommentCard comment={comment} />
              </div>
            ))
          ) : (
            <div className="text-center py-12 px-6 bg-base-200 rounded-2xl border border-dashed border-base-300/50">
              <FileCode className="w-12 h-12 mx-auto text-base-content/30 mb-4" />
              <h3 className="text-xl font-bold text-base-content/80">No Specific Comments</h3>
              <p className="text-base-content/60 mt-2">The AI agent did not leave any specific line-by-line comments for this review.</p>
            </div>
          )}
        </div>
      </section>
    </div>
  );
};

export default ReviewDetailPage;