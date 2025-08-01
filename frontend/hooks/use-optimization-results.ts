"use client";

import { useState, useEffect } from "react";
import { useMockData } from "@/lib/mock-data";

export function useOptimizationResults() {
  const { optimizationResults } = useMockData();
  const [isLoading, setIsLoading] = useState(true);
  const [data, setData] = useState(optimizationResults);

  useEffect(() => {
    // Listen to optimization events
    const handleOptimizationComplete = () => {
      setIsLoading(false);
      setData(optimizationResults);
    };

    // Register event listener
    window.addEventListener("optimization-complete", handleOptimizationComplete);

    // Cleanup
    return () => {
      window.removeEventListener("optimization-complete", handleOptimizationComplete);
    };
  }, [optimizationResults]);

  return {
    data,
    isLoading,
  };
}