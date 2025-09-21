"use client";

import React from 'react';

/**
 * A skeleton loader component for the main dashboard page.
 * Displays placeholders for stats and the reviews table while data is loading.
 */
const DashboardSkeleton = () => {
  console.log("Rendering DashboardSkeleton");

  return (
    <div className="w-full animate-pulse" aria-label="Loading dashboard data">
      {/* Stats Skeleton */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="skeleton h-32 w-full bg-base-200/50 rounded-2xl"></div>
        <div className="skeleton h-32 w-full bg-base-200/50 rounded-2xl"></div>
        <div className="skeleton h-32 w-full bg-base-200/50 rounded-2xl"></div>
        <div className="skeleton h-32 w-full bg-base-200/50 rounded-2xl"></div>
      </div>

      {/* Table Skeleton */}
      <div className="space-y-4 bg-base-200/50 p-6 rounded-2xl">
        {/* Table Header Skeleton */}
        <div className="skeleton h-12 w-full bg-base-300/50 rounded-lg"></div>
        
        {/* Table Rows Skeleton */}
        <div className="space-y-3">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="skeleton h-14 w-full bg-base-300/50 rounded-lg"></div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default DashboardSkeleton;