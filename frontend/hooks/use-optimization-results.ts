"use client";

import { useState, useEffect } from "react";

export function useOptimizationResults() {
  const [data, setData] = useState({
    optimizedSpend: {
      'Facebook': 28000,
      'Google Search': 45000,
      'Instagram': 22000,
      'LinkedIn': 18000,
      'Twitter': 12000,
    },
    performanceMetrics: {
      expectedRevenue: 312000,
      expectedROI: 2.49,
      expectedConversions: 9240,
      budgetUtilization: 100.0,
    },
    totalBudget: 125000,
    timeHorizon: 3,
  });
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Listen to optimization events from the API calls
    const handleOptimizationComplete = (event: any) => {
      setIsLoading(false);
      setData(event.detail);
    };

    // Register event listener
    window.addEventListener("optimization-complete", handleOptimizationComplete);

    // Initial load
    const timer = setTimeout(() => {
      setIsLoading(false);
    }, 1000);

    // Cleanup
    return () => {
      window.removeEventListener("optimization-complete", handleOptimizationComplete);
      clearTimeout(timer);
    };
  }, []);

  return {
    data,
    isLoading,
  };
}