"use client";

import { useState, useEffect } from "react";

interface OptimizationData {
  optimizedSpend: {
    [key: string]: number;
  };
  performanceMetrics: {
    expectedRevenue: number;
    expectedROI: number;
    expectedConversions: number;
    budgetUtilization: number;
  };
  totalBudget: number;
  timeHorizon: number;
  channelComparison: Array<{
    channel: string;
    current: number;
    optimized: number;
  }>;
  currentAllocation: Array<{
    name: string;
    value: number;
    rawValue: string;
  }>;
  optimizedAllocation: Array<{
    name: string;
    value: number;
    rawValue: string;
  }>;
  projectedTimeline?: Array<{
    month: number;
    current: number;
    optimized: number;
  }>;
}

export function useOptimizationResults() {
  const [data, setData] = useState<OptimizationData>({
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
    channelComparison: [
      { channel: 'Facebook', current: 35000, optimized: 28000 },
      { channel: 'Google Search', current: 40000, optimized: 45000 },
      { channel: 'Instagram', current: 25000, optimized: 22000 },
      { channel: 'LinkedIn', current: 15000, optimized: 18000 },
      { channel: 'Twitter', current: 10000, optimized: 12000 },
    ],
    currentAllocation: [
      { name: 'Facebook', value: 28.0, rawValue: '$35,000' },
      { name: 'Google Search', value: 32.0, rawValue: '$40,000' },
      { name: 'Instagram', value: 20.0, rawValue: '$25,000' },
      { name: 'LinkedIn', value: 12.0, rawValue: '$15,000' },
      { name: 'Twitter', value: 8.0, rawValue: '$10,000' },
    ],
    optimizedAllocation: [
      { name: 'Facebook', value: 22.4, rawValue: '$28,000' },
      { name: 'Google Search', value: 36.0, rawValue: '$45,000' },
      { name: 'Instagram', value: 17.6, rawValue: '$22,000' },
      { name: 'LinkedIn', value: 14.4, rawValue: '$18,000' },
      { name: 'Twitter', value: 9.6, rawValue: '$12,000' },
    ],
    projectedTimeline: [
      { month: 1, current: 2800, optimized: 3080 },
      { month: 2, current: 2850, optimized: 3150 },
      { month: 3, current: 2900, optimized: 3220 },
      { month: 4, current: 2950, optimized: 3290 },
      { month: 5, current: 3000, optimized: 3360 },
      { month: 6, current: 3050, optimized: 3430 },
    ],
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