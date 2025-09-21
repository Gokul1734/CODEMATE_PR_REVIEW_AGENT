"use client";

import { Search, Filter, ArrowDownUp } from 'lucide-react';

/**
 * A component containing all the filter, sort, and search controls for the dashboard.
 * @param {object} props - The component props.
 * @param {string} props.searchQuery - The current search query.
 * @param {Function} props.onSearchChange - Handler for search input changes.
 * @param {string} props.repoFilter - The current repository filter.
 * @param {Function} props.onRepoFilterChange - Handler for repository filter changes.
 * @param {string} props.statusFilter - The current status filter.
 * @param {Function} props.onStatusFilterChange - Handler for status filter changes.
 * @param {string} props.sortOption - The current sort option.
 * @param {Function} props.onSortOptionChange - Handler for sort option changes.
 * @param {Array<string>} props.repoOptions - An array of unique repository names.
 */
const DashboardControls = ({
  searchQuery,
  onSearchChange,
  repoFilter,
  onRepoFilterChange,
  statusFilter,
  onStatusFilterChange,
  sortOption,
  onSortOptionChange,
  repoOptions = [],
}) => {
  console.log("Rendering DashboardControls with props:", { searchQuery, repoFilter, statusFilter, sortOption });

  return (
    <div className="card bg-base-200/80 shadow-md border border-base-300/50 transition-all duration-300 hover:shadow-lg">
      <div className="card-body p-4 md:p-6">
        <div className="flex flex-col md:flex-row flex-wrap items-end gap-4">
          
          {/* Search Input */}
          <div className="form-control w-full flex-grow min-w-[250px]">
            <label className="label py-1">
              <span className="label-text font-medium flex items-center gap-2">
                <Search className="w-4 h-4 text-base-content/70" />
                Search
              </span>
            </label>
            <input
              type="text"
              placeholder="By title, author, PR..."
              className="input input-bordered w-full"
              value={searchQuery}
              onChange={onSearchChange}
              aria-label="Search reviews"
            />
          </div>

          {/* Repository Filter */}
          <div className="form-control w-full sm:w-auto md:w-48">
            <label className="label py-1">
              <span className="label-text font-medium flex items-center gap-2">
                <Filter className="w-4 h-4 text-base-content/70" />
                Repository
              </span>
            </label>
            <select
              className="select select-bordered w-full"
              value={repoFilter}
              onChange={onRepoFilterChange}
              aria-label="Filter by repository"
            >
              <option value="">All Repositories</option>
              {repoOptions.map((repo) => (
                <option key={repo} value={repo}>
                  {repo}
                </option>
              ))}
            </select>
          </div>

          {/* Status Filter */}
          <div className="form-control w-full sm:w-auto md:w-48">
            <label className="label py-1">
              <span className="label-text font-medium flex items-center gap-2">
                <Filter className="w-4 h-4 text-base-content/70" />
                Status
              </span>
            </label>
            <select
              className="select select-bordered w-full"
              value={statusFilter}
              onChange={onStatusFilterChange}
              aria-label="Filter by status"
            >
              <option value="">All Statuses</option>
              <option value="Approved">Approved</option>
              <option value="Changes Requested">Changes Requested</option>
              <option value="Pending">Pending</option>
            </select>
          </div>

          {/* Sort Controls */}
          <div className="form-control w-full sm:w-auto md:w-56">
            <label className="label py-1">
              <span className="label-text font-medium flex items-center gap-2">
                <ArrowDownUp className="w-4 h-4 text-base-content/70" />
                Sort By
              </span>
            </label>
            <select
              className="select select-bordered w-full"
              value={sortOption}
              onChange={onSortOptionChange}
              aria-label="Sort reviews"
            >
              <option value="default">Default</option>
              <option value="score-desc">Score (High to Low)</option>
              <option value="score-asc">Score (Low to High)</option>
              <option value="date-desc">Date (Newest First)</option>
              <option value="date-asc">Date (Oldest First)</option>
            </select>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DashboardControls;