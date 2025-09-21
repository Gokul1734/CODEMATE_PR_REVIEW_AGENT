"use client";

import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

/**
 * A chart component to display the number of PR reviews over time.
 * @param {object} props - The component props.
 * @param {Array<object>} props.data - An array of timeline data (e.g., [{ date: '2023-10-26', count: 10 }, ...]).
 */
const ReviewsTimelineChart = ({ data }) => {
  console.log("Rendering ReviewsTimelineChart with data:", data);

  const CustomTooltip = ({ active, payload, label }) => {
    if (active && payload && payload.length) {
      return (
        <div className="p-4 bg-base-100/90 backdrop-blur-sm border border-base-300 rounded-lg shadow-lg">
          <p className="label font-bold text-base-content">{`Date: ${label}`}</p>
          <p className="intro text-secondary">{`Reviews: ${payload[0].value}`}</p>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="card bg-base-200 shadow-lg border border-base-300/50 transition-all duration-300 hover:shadow-xl hover:-translate-y-1">
      <div className="card-body">
        <h2 className="card-title text-base-content/80 mb-4">Reviews Over Time</h2>
        <div style={{ width: '100%', height: 400 }}>
          <ResponsiveContainer>
            <LineChart
              data={data}
              margin={{
                top: 5,
                right: 20,
                left: -10,
                bottom: 5,
              }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--b3))" />
              <XAxis dataKey="date" stroke="hsl(var(--bc) / 0.6)" />
              <YAxis allowDecimals={false} stroke="hsl(var(--bc) / 0.6)" />
              <Tooltip content={<CustomTooltip />} cursor={{ stroke: 'hsl(var(--s))', strokeWidth: 1, strokeDasharray: '3 3' }} />
              <Legend wrapperStyle={{ paddingTop: '20px' }} />
              <Line type="monotone" dataKey="count" name="Reviews per Day" stroke="hsl(var(--s))" strokeWidth={2} activeDot={{ r: 8, strokeWidth: 2, fill: 'hsl(var(--s))' }} dot={{ r: 4, strokeWidth: 2 }} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};

export default ReviewsTimelineChart;