"use client";

import { useState, useEffect } from 'react';

/**
 * Custom hook that debounces a value. It will only update the returned value
 * when the input value has not changed for a specified amount of time.
 *
 * @param {*} value The value to be debounced.
 * @param {number} delay The debounce delay in milliseconds. Defaults to 500ms.
 * @returns {*} The debounced value.
 */
const useDebounce = (value, delay = 500) => {
  // State to store the debounced value
  const [debouncedValue, setDebouncedValue] = useState(value);

  useEffect(() => {
    console.log(`useDebounce: Value changed to "${value}". Setting timeout for ${delay}ms.`);
    
    // Set up a timer to update the debounced value after the specified delay
    const handler = setTimeout(() => {
      console.log(`useDebounce: Timeout completed. Updating debounced value to "${value}".`);
      setDebouncedValue(value);
    }, delay);

    // Clean up the timer if the value or delay changes before the timer completes.
    // This is the core of the debounce logic.
    return () => {
      console.log(`useDebounce: Cleanup triggered. Clearing timeout for value "${value}".`);
      clearTimeout(handler);
    };
  }, [value, delay]); // Only re-run the effect if value or delay changes

  return debouncedValue;
};

export default useDebounce;