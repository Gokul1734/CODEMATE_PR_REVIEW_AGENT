"use client";

import React from 'react';

/**
 * A card component to display a single statistic.
 * @param {object} props - The component props.
 * @param {string} props.title - The title of the statistic.
 * @param {string|number} props.value - The value of the statistic.
 * @param {string} props.description - A short description or context for the statistic.
 */
const StatCard = ({ title, value, description }) => {
  console.log(`Rendering StatCard: title=${title}, value=${value}`);
  
  return (
    <div className="stats shadow-lg bg-base-200 rounded-2xl transition-all duration-300 hover:shadow-xl hover:-translate-y-1 border border-base-300/50">
      <div className="stat p-6">
        <div className="stat-title text-base-content/70 font-medium">{title}</div>
        <div className="stat-value text-primary text-4xl font-extrabold">{value}</div>
        <div className="stat-desc text-base-content/50 mt-1">{description}</div>
      </div>
    </div>
  );
};

export default StatCard;