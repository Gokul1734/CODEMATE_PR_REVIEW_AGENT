"use client";

import { useEffect, useState } from 'react';

/**
 * A card component to visualize the PR review score using a radial progress bar.
 * @param {object} props - The component props.
 * @param {number} props.score - The review score (0-10).
 */
const ScoreCard = ({ score }) => {
  console.log("ScoreCard: Rendering with score:", score);
  const [displayScore, setDisplayScore] = useState(0);

  const scoreValue = score * 10;

  const getColor = (s) => {
    if (s > 8) return 'text-success';
    if (s >= 5) return 'text-warning';
    return 'text-error';
  };

  const colorClass = getColor(score);

  // Animate the progress bar on mount for a nice visual effect
  useEffect(() => {
    console.log("ScoreCard: Animating score progress.");
    const timer = setTimeout(() => setDisplayScore(scoreValue), 100);
    return () => clearTimeout(timer);
  }, [scoreValue]);

  return (
    <div className="card bg-base-200 shadow-xl border border-base-300/50 transition-all duration-300 hover:shadow-2xl hover:-translate-y-1">
      <div className="card-body items-center text-center">
        <h2 className="card-title text-base-content/80 mb-4">Quality Score</h2>
        <div
          className={`relative radial-progress ${colorClass} transition-all duration-1000 ease-out`}
          style={{ "--value": displayScore, "--size": "12rem", "--thickness": "1rem" }}
          role="progressbar"
          aria-valuenow={score}
          aria-valuemin="0"
          aria-valuemax="10"
        >
          <div className="absolute inset-0 flex items-center justify-center">
            <span className={`text-5xl font-extrabold ${colorClass} drop-shadow-lg`}>{score.toFixed(1)}</span>
          </div>
        </div>
        <p className="text-base-content/60 mt-4">Out of 10.0</p>
      </div>
    </div>
  );
};

export default ScoreCard;