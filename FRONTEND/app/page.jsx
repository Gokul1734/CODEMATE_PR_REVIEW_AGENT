"use client";

import { useState, useEffect, useMemo } from 'react';
import dataService from '@/lib/dataService';
import useDebounce from '@/hooks/useDebounce';
import DashboardSkeleton from '@/components/dashboard/DashboardSkeleton';
import ReviewsTable from '@/components/dashboard/ReviewsTable';
import StatCard from '@/components/dashboard/StatCard';
import DashboardControls from '@/components/dashboard/DashboardControls';
import AnalyzeModal from '@/components/dashboard/AnalyzeModal';
import { AlertCircle, BarChart2, RefreshCw, Server, Database, Plus } from 'lucide-react';

const HomePage = () => {
  // --- State Management ---
  const [stats, setStats] = useState({ total: 0, average_score: 0, approved: 0 });
  const [reviews, setReviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [refreshing, setRefreshing] = useState(false);
  const [showAnalyzeModal, setShowAnalyzeModal] = useState(false);

  // State for interactive controls
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [repoFilter, setRepoFilter] = useState('');
  const [sortOption, setSortOption] = useState('date-desc'); // Default sort by newest

  // Debounce search query to avoid excessive re-renders
  const debouncedSearchQuery = useDebounce(searchQuery, 300);

  // --- Initial Data Loading ---
  useEffect(() => {
    loadDashboardData();
  }, []); // Empty dependency array ensures this runs only once on mount

  const loadDashboardData = async () => {
    console.log("Dashboard: Loading data...");
    setLoading(true);
    setError(null);

    try {
      // Load reviews and stats in parallel
      const [reviewsData, statsData] = await Promise.all([
        dataService.getReviews(),
        dataService.getStats()
      ]);

      console.log("Dashboard: Data loaded successfully", { reviewsData, statsData });
      setReviews(reviewsData);
      setStats(statsData);
    } catch (e) {
      console.error("Dashboard: Failed to load data.", e);
      setError("Failed to load dashboard data. Please try refreshing.");
    } finally {
      setLoading(false);
    }
  };

  const handleRefresh = async () => {
    console.log("Dashboard: Refreshing data...");
    setRefreshing(true);
    
    try {
      const [reviewsData, statsData] = await Promise.all([
        dataService.getReviews(),
        dataService.getStats()
      ]);

      setReviews(reviewsData);
      setStats(statsData);
      console.log("Dashboard: Data refreshed successfully");
    } catch (e) {
      console.error("Dashboard: Failed to refresh data.", e);
      setError("Failed to refresh data. Please try again.");
    } finally {
      setRefreshing(false);
    }
  };

  const handleAnalysisComplete = () => {
    console.log("Analysis completed, refreshing data...");
    handleRefresh();
  };

  // --- Dynamic Options for Filters ---
  const repoOptions = useMemo(() => {
    console.log("Calculating unique repository options.");
    return [...new Set(reviews.map(r => r.repository))];
  }, [reviews]);

  // --- Data Processing: Filtering and Sorting ---
  const filteredReviews = useMemo(() => {
    console.log("Recalculating filtered reviews with:", { debouncedSearchQuery, statusFilter, repoFilter, sortOption });
    let processedReviews = [...reviews];

    // 1. Filter by Search Query (case-insensitive)
    if (debouncedSearchQuery) {
      processedReviews = processedReviews.filter(review =>
        review.pr_title.toLowerCase().includes(debouncedSearchQuery.toLowerCase())
      );
    }

    // 2. Filter by Repository
    if (repoFilter) {
      processedReviews = processedReviews.filter(review => review.repository === repoFilter);
    }

    // 3. Filter by Status
    if (statusFilter) {
      processedReviews = processedReviews.filter(review => review.status === statusFilter);
    }

    // 4. Sort
    switch (sortOption) {
      case 'score-desc':
        processedReviews.sort((a, b) => b.score - a.score);
        break;
      case 'score-asc':
        processedReviews.sort((a, b) => a.score - b.score);
        break;
      case 'date-desc':
        processedReviews.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));
        break;
      case 'date-asc':
        processedReviews.sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp));
        break;
      default:
        // 'default' case or if sortOption is unrecognized, sort by date descending
        processedReviews.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));
        break;
    }
    
    console.log("Filtered reviews count:", processedReviews.length);
    return processedReviews;
  }, [reviews, debouncedSearchQuery, statusFilter, repoFilter, sortOption]);


  // --- Render Logic ---
  if (loading) {
    return <DashboardSkeleton />;
  }

  if (error) {
    return (
      <div className="flex items-center justify-center h-full">
        <div role="alert" className="alert alert-error shadow-lg max-w-md">
          <AlertCircle className="w-6 h-6" />
          <div>
            <h3 className="font-bold">Error!</h3>
            <div className="text-xs">{error}</div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <header className="animate-fade-in-down" style={{ animationDelay: '100ms' }}>
        <h1 className="text-4xl md:text-5xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-primary to-secondary">Dashboard</h1>
        <p className="text-base-content/60 mt-1">Overview of AI-powered PR reviews.</p>
      </header>

      {/* Stats Section (shows global stats) */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="animate-fade-in" style={{ animationDelay: '200ms' }}>
          <StatCard 
            title="Total Reviews" 
            value={stats.total} 
            description="All PRs analyzed by the agent"
          />
        </div>
        <div className="animate-fade-in" style={{ animationDelay: '300ms' }}>
          <StatCard 
            title="Average Score" 
            value={stats.average_score.toFixed(2)} 
            description="Quality score across all reviews"
          />
        </div>
        <div className="animate-fade-in" style={{ animationDelay: '400ms' }}>
           <StatCard 
            title="Approved PRs" 
            value={stats.approved} 
            description="PRs that met quality standards"
          />
        </div>
         <div className="animate-fade-in" style={{ animationDelay: '500ms' }}>
           <div className="stats shadow-lg bg-base-200 rounded-2xl transition-all duration-300 hover:shadow-xl hover:-translate-y-1 border border-base-300/50 h-full">
             <div className="stat p-6 flex flex-col justify-center">
                  <div className="stat-title text-base-content/70 font-medium">Approval Rate</div>
                  <div className="stat-value text-success text-4xl font-extrabold">
                    {stats.total > 0 ? stats.approval_rate : '0.0'}%
                  </div>
                  <div className="stat-desc text-base-content/50 mt-1">Percentage of approved PRs</div>
              </div>
          </div>
        </div>
      </section>

      {/* Interactive Reviews Section */}
      <section className="space-y-6 animate-fade-in-up" style={{ animationDelay: '600ms' }}>
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <h2 className="text-2xl font-bold text-base-content">All Reviews</h2>
            <div className="flex items-center gap-2 text-sm">
              {dataService.isUsingBackend() ? (
                <div className="flex items-center gap-1 text-success">
                  <Server className="w-4 h-4" />
                  <span>Live Data</span>
                </div>
              ) : (
                <div className="flex items-center gap-1 text-warning">
                  <Database className="w-4 h-4" />
                  <span>Demo Data</span>
                </div>
              )}
            </div>
          </div>
          <div className="flex items-center gap-2">
            <button 
              className="btn btn-sm btn-primary"
              onClick={() => setShowAnalyzeModal(true)}
            >
              <Plus className="w-4 h-4 mr-2" />
              Analyze PR
            </button>
            <button 
              className={`btn btn-sm btn-outline btn-primary ${refreshing ? 'loading' : ''}`}
              onClick={handleRefresh}
              disabled={refreshing}
            >
              {!refreshing && <RefreshCw className="w-4 h-4 mr-2" />}
              {refreshing ? 'Refreshing...' : 'Refresh'}
            </button>
            <button className="btn btn-sm btn-outline btn-primary">Export CSV</button>
            <button className="btn btn-sm btn-ghost btn-square" aria-label="View Charts">
              <BarChart2 className="w-5 h-5" />
            </button>
          </div>
        </div>
        
        <DashboardControls
          searchQuery={searchQuery}
          onSearchChange={(e) => setSearchQuery(e.target.value)}
          repoFilter={repoFilter}
          onRepoFilterChange={(e) => setRepoFilter(e.target.value)}
          statusFilter={statusFilter}
          onStatusFilterChange={(e) => setStatusFilter(e.target.value)}
          sortOption={sortOption}
          onSortOptionChange={(e) => setSortOption(e.target.value)}
          repoOptions={repoOptions}
        />

        <ReviewsTable reviews={filteredReviews} />
      </section>

      <AnalyzeModal
        isOpen={showAnalyzeModal}
        onClose={() => setShowAnalyzeModal(false)}
        onAnalysisComplete={handleAnalysisComplete}
      />
    </div>
  );
};

export default HomePage;