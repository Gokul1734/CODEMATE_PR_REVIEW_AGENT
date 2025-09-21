"use client";

import React from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

/**
 * A chart component to display the distribution of PR review scores.
 * @param {object} props - The component props.
 * @param {Array<object>} props.data - An array of score distribution data (e.g., [{ score: 1, count: 5 }, ...]).
 */
const ScoreDistributionChart = ({ data }) => {
  console.log("Rendering ScoreDistributionChart with data:", data);

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="p-4 bg-base-100/90 backdrop-blur-sm border border-base-300 rounded-lg shadow-lg">
          <p className="label font-bold text-base-content">{`Score: ${label}`}</p>
          <p className="intro text-primary">{`Reviews: ${payload[0].value}`}</p>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="card bg-base-200 shadow-lg border border-base-300/50 transition-all duration-300 hover:shadow-xl hover:-translate-y-1">
      <div className="card-body">
        <h2 className="card-title text-base-content/80 mb-4">Score Distribution</h2>
        <div style={{ width: '100%', height: 400 }}>
          <ResponsiveContainer>
            <BarChart
              data={data}
              margin={{
                top: 5,
                right: 20,
                left: -10,
                bottom: 5,
              }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--b3))" />
              <XAxis dataKey="score" stroke="hsl(var(--bc) / 0.6)" />
              <YAxis allowDecimals={false} stroke="hsl(var(--bc) / 0.6)" />
              <Tooltip content={<CustomTooltip />} cursor={{ fill: 'hsl(var(--p) / 0.1)' }} />
              <Legend wrapperStyle={{ paddingTop: '20px' }} />
              <Bar dataKey="count" name="Number of Reviews" fill="hsl(var(--p))" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};

export default ScoreDistributionChart;