"use client";

import { useEffect } from 'react';
import { AlertTriangle, RefreshCw } from 'lucide-react';

/**
 * A custom error boundary component for the application.
 * This client component catches errors in nested routes and provides a way to recover.
 * @param {object} props - The component props.
 * @param {Error} props.error - The error that was thrown.
 * @param {() => void} props.reset - A function to reset the error boundary, re-rendering the component.
 */
export default function Error({ error, reset }) {
  useEffect(() => {
    // Log the error to the console for debugging purposes.
    // In a production environment, you would send this to an error reporting service.
    console.error("Caught an error boundary:", error);
  }, [error]);

  return (
    <div className="flex flex-col items-center justify-center h-full text-center p-6 bg-base-100/50">
      <div className="card bg-base-200 shadow-2xl p-8 md:p-12 rounded-2xl border border-error/20">
        <div className="card-body items-center text-center">
          <div className="p-4 bg-error/10 rounded-full mb-6">
            <AlertTriangle className="w-16 h-16 md:w-20 md:h-20 text-error animate-pulse" />
          </div>
          <h2 className="card-title text-3xl md:text-4xl font-bold text-error-content">
            Something went wrong!
          </h2>
          <p className="text-base-content/60 mt-4 mb-6 max-w-sm">
            An unexpected error occurred. You can try to reload the page.
          </p>
          
          {/* Optional: Display error message in development for easier debugging */}
          {process.env.NODE_ENV === 'development' && (
            <div className="mockup-code bg-base-300/70 text-left text-xs w-full max-w-md my-4">
              <pre data-prefix=">" className="text-error"><code>{error.message}</code></pre>
            </div>
          )}

          <div className="card-actions justify-center mt-4">
            <button
              onClick={
                // Attempt to recover by trying to re-render the segment
                () => reset()
              }
              className="btn btn-error btn-wide shadow-lg hover:shadow-error/50 transition-all duration-300 hover:-translate-y-1"
            >
              <RefreshCw className="w-4 h-4 mr-2" />
              Try Again
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}