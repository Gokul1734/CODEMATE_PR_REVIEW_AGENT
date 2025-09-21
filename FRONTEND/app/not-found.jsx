import Link from 'next/link';
import { SearchX } from 'lucide-react';

/**
 * A custom 404 Not Found page.
 * This is a server component that Next.js automatically renders for non-existent routes.
 */
const NotFound = () => {
  console.log("Rendering 404 Not Found page.");

  return (
    <div className="flex flex-col items-center justify-center h-full text-center p-6 bg-base-100/50">
      <div className="card bg-base-200 shadow-2xl p-8 md:p-12 rounded-2xl transform hover:scale-105 transition-transform duration-300 border border-base-300/50">
        <div className="card-body items-center text-center">
          <div className="p-4 bg-primary/10 rounded-full mb-6">
            <SearchX className="w-16 h-16 md:w-20 md:h-20 text-primary" />
          </div>
          <h1 className="text-5xl md:text-7xl font-black text-transparent bg-clip-text bg-gradient-to-br from-primary to-secondary mb-2">
            404
          </h1>
          <p className="text-xl md:text-2xl font-bold text-base-content mt-2">
            Page Not Found
          </p>
          <p className="text-base-content/60 mt-4 mb-8 max-w-sm">
            Sorry, we couldn't find the page you're looking for. It might have been moved or deleted.
          </p>
          <div className="card-actions justify-center mt-4">
            <Link href="/" className="btn btn-primary btn-wide shadow-lg hover:shadow-primary/50 transition-all duration-300 hover:-translate-y-1">
              Return to Dashboard
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
};

export default NotFound;