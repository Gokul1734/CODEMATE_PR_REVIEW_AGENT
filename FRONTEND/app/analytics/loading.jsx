import React from 'react';

/**
 * A skeleton loader component for the Analytics page.
 * Displays placeholders for the page title and charts while data is loading.
 */
const AnalyticsLoadingSkeleton = () => {
  console.log("Rendering AnalyticsLoadingSkeleton");

  return (
    <div className="p-4 md:p-8 max-w-7xl mx-auto w-full animate-pulse" aria-label="Loading analytics data">
      {/* Page Title Skeleton */}
      <div className="skeleton h-12 w-72 mb-12 bg-base-200/50 rounded-lg"></div>

      {/* Chart Skeletons */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="skeleton h-96 w-full bg-base-200/50 rounded-2xl"></div>
        <div className="skeleton h-96 w-full bg-base-200/50 rounded-2xl"></div>
      </div>
    </div>
  );
};

export default AnalyticsLoadingSkeleton;