"use client";

import { useState, useEffect } from "react";
import { useMockData } from "@/lib/mock-data";

// Main summary data hook
export function useDashboardData() {
  const { summaryData } = useMockData();
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => {
      setIsLoading(false);
    }, 1000);

    return () => clearTimeout(timer);
  }, []);

  return {
    summaryData,
    isLoading,
  };
}

// Conversion trend data hook
export function useConversionTrendData() {
  const { conversionTrendData } = useMockData();
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => {
      setIsLoading(false);
    }, 1000);

    return () => clearTimeout(timer);
  }, []);

  return {
    data: conversionTrendData,
    isLoading,
  };
}

// Spend per channel data hook
export function useSpendPerChannelData() {
  const { spendPerChannelData } = useMockData();
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => {
      setIsLoading(false);
    }, 1000);

    return () => clearTimeout(timer);
  }, []);

  return {
    data: spendPerChannelData,
    isLoading,
  };
}

// Efficiency metrics data hook
export function useEfficiencyMetricsData() {
  const { efficiencyMetricsData } = useMockData();
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => {
      setIsLoading(false);
    }, 1000);

    return () => clearTimeout(timer);
  }, []);

  return {
    data: efficiencyMetricsData,
    isLoading,
  };
}

// ROI by channel data hook
export function useROIByChannelData() {
  const { roiByChannelData } = useMockData();
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => {
      setIsLoading(false);
    }, 1000);

    return () => clearTimeout(timer);
  }, []);

  return {
    data: roiByChannelData,
    isLoading,
  };
}

// Spend contribution data hook
export function useSpendContributionData() {
  const { spendContributionData } = useMockData();
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => {
      setIsLoading(false);
    }, 1000);

    return () => clearTimeout(timer);
  }, []);

  return {
    data: spendContributionData,
    isLoading,
  };
}

// Channel dynamics data hook
export function useChannelDynamicsData(channel: string) {
  const { channelDynamicsData } = useMockData();
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => {
      setIsLoading(false);
    }, 1000);

    return () => clearTimeout(timer);
  }, [channel]);

  return {
    data: (channelDynamicsData as any)[channel] || channelDynamicsData.facebook,
    isLoading,
  };
}

// Adstock data hook
export function useAdstockData(channel: string) {
  const { adstockData } = useMockData();
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const timer = setTimeout(() => {
      setIsLoading(false);
    }, 1000);

    return () => clearTimeout(timer);
  }, [channel]);

  const channelData = (adstockData as any)[channel] || adstockData.facebook;

  return {
    data: channelData.curve,
    parameters: channelData.parameters,
    isLoading,
  };
}