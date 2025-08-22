"use client";

import { useState, useEffect } from "react";

// Types for efficiency metrics
interface EfficiencyMetricsData {
  channel: string;
  roas: number;
  cpa: number;
  cpl: number;
  cpc: number;
  roas_change: number;
  cpa_change: number;
  cpl_change: number;
  cpc_change: number;
}

// Types for conversion trend
interface ConversionTrendData {
  date: string;
  conversions: number;
  conversionRate: number;
  revenue: number;
}

// Types for spend per channel
interface SpendPerChannelData {
  channel: string;
  spend: number;
  percentage: number;
  revenue: number;
}

// Types for ROI by channel
interface ROIByChannelData {
  channel: string;
  roi: number;
  spend: number;
  revenue: number;
}

// Types for spend contribution
interface SpendContributionData {
  channel: string;
  spend: number;
  percentage: number;
  revenue: number;
  conversions: number;
  conversionShare: number;
  spendShare: number;
}

// Types for channel dynamics
interface ChannelDynamicsData {
  date: string;
  spend: number;
  impressions: number;
  clicks: number;
  conversions: number;
  cpa: number;
  cpl: number;
  cpc: number;
  ctr: number;
}

// Types for adstock
interface AdstockData {
  x: number;
  y: number;
}

interface AdstockParameters {
  decayRate: number;
  halfLife: number;
  maxEffect: number;
}

// Main summary data hook
export function useDashboardData() {
  const [summaryData, setSummaryData] = useState({
    totalSpend: 0,
    totalImpressions: 0,
    totalConversions: 0,
    averageROI: 0,
    spendChange: 0,
    impressionsChange: 0,
    conversionsChange: 0,
    roiChange: 0
  });
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        // Add cache-busting timestamp and proper headers
        const timestamp = new Date().getTime();
        const response = await fetch(`http://localhost:5001/api/analytics/summary?t=${timestamp}`, {
          method: 'GET',
          headers: {
            'Accept': 'application/json',
            'Content-Type': 'application/json',
          },
          cache: 'no-cache'
        });
        
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const data = await response.json();
        console.log('✅ Summary data fetched successfully:', data);
        setSummaryData(data);
      } catch (error) {
        console.error('❌ Failed to fetch summary data:', error);
        if (error instanceof Error) {
          console.error('Error details:', {
            message: error.message,
            name: error.name,
            stack: error.stack
          });
        }
        // Fallback to mock data on error
        setSummaryData({
          totalSpend: 125000,
          totalImpressions: 5200000,
          totalConversions: 8420,
          averageROI: 2.4,
          spendChange: 12.5,
          impressionsChange: 8.2,
          conversionsChange: 15.3,
          roiChange: 5.1
        });
      } finally {
        setIsLoading(false);
      }
    };

    fetchData();
  }, []);

  return {
    summaryData,
    isLoading,
  };
}

// Conversion trend data hook
export function useConversionTrendData() {
  const [data, setData] = useState<ConversionTrendData[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await fetch('http://localhost:5001/api/analytics/conversion-trend');
        const result = await response.json();
        setData(result);
      } catch (error) {
        console.error('Failed to fetch conversion trend data:', error);
        // Fallback to mock data
        const mockData: ConversionTrendData[] = Array.from({ length: 30 }, (_, i) => {
          const date = new Date();
          date.setDate(date.getDate() - (29 - i));
          return {
            date: date.toISOString().split('T')[0],
            conversions: Math.floor(Math.random() * 200) + 150,
            conversionRate: Math.random() * 0.05 + 0.02,
            revenue: Math.random() * 5000 + 2000,
          };
        });
        setData(mockData);
      } finally {
        setIsLoading(false);
      }
    };

    fetchData();
  }, []);

  return {
    data,
    isLoading,
  };
}

// Spend per channel data hook
export function useSpendPerChannelData() {
  const [data, setData] = useState<SpendPerChannelData[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await fetch('http://localhost:5001/api/analytics/spend-per-channel');
        const result = await response.json();
        setData(result);
      } catch (error) {
        console.error('Failed to fetch spend per channel data:', error);
        setData([
          { channel: 'Facebook', spend: 35000, percentage: 28, revenue: 84000 },
          { channel: 'Google Search', spend: 40000, percentage: 32, revenue: 96000 },
          { channel: 'Instagram', spend: 25000, percentage: 20, revenue: 60000 },
          { channel: 'LinkedIn', spend: 15000, percentage: 12, revenue: 36000 },
          { channel: 'Twitter', spend: 10000, percentage: 8, revenue: 24000 },
        ]);
      } finally {
        setIsLoading(false);
      }
    };

    fetchData();
  }, []);

  return {
    data,
    isLoading,
  };
}

// Efficiency metrics data hook
export function useEfficiencyMetricsData() {
  const [data, setData] = useState<EfficiencyMetricsData[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const timestamp = new Date().getTime();
        const response = await fetch(`http://localhost:5001/api/analytics/efficiency-metrics?t=${timestamp}`, {
          method: 'GET',
          headers: {
            'Accept': 'application/json',
            'Content-Type': 'application/json',
          },
          cache: 'no-cache'
        });
        
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const result = await response.json();
        console.log('✅ Efficiency metrics fetched successfully:', result.length, 'channels');
        setData(result);
      } catch (error) {
        console.error('❌ Failed to fetch efficiency metrics data:', error);
        if (error instanceof Error) {
          console.error('Error details:', {
            message: error.message,
            name: error.name,
            stack: error.stack
          });
        }
        setData([
          { 
            channel: 'Facebook', 
            roas: 2.4, 
            cpa: 25.50, 
            cpl: 12.30, 
            cpc: 1.25, 
            roas_change: 5.2,
            cpa_change: -3.1,
            cpl_change: -2.5,
            cpc_change: 1.8
          },
          { 
            channel: 'Google Search', 
            roas: 2.8, 
            cpa: 22.80, 
            cpl: 10.50, 
            cpc: 1.80, 
            roas_change: 7.3,
            cpa_change: -5.2,
            cpl_change: -4.1,
            cpc_change: 2.1
          },
          { 
            channel: 'Instagram', 
            roas: 2.1, 
            cpa: 28.90, 
            cpl: 14.20, 
            cpc: 1.15, 
            roas_change: 3.8,
            cpa_change: -1.9,
            cpl_change: -1.2,
            cpc_change: 0.9
          },
          { 
            channel: 'LinkedIn', 
            roas: 1.9, 
            cpa: 35.60, 
            cpl: 18.40, 
            cpc: 2.50, 
            roas_change: 2.1,
            cpa_change: -0.8,
            cpl_change: -0.5,
            cpc_change: 3.2
          },
          { 
            channel: 'Twitter', 
            roas: 2.2, 
            cpa: 26.80, 
            cpl: 13.90, 
            cpc: 0.95, 
            roas_change: 4.5,
            cpa_change: -2.3,
            cpl_change: -1.8,
            cpc_change: 0.7
          },
        ]);
      } finally {
        setIsLoading(false);
      }
    };

    fetchData();
  }, []);

  return {
    data,
    isLoading,
  };
}

// ROI by channel data hook
export function useROIByChannelData() {
  const [data, setData] = useState<ROIByChannelData[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const timestamp = new Date().getTime();
        const response = await fetch(`http://localhost:5001/api/analytics/roi-by-channel?t=${timestamp}`, {
          method: 'GET',
          headers: {
            'Accept': 'application/json',
            'Content-Type': 'application/json',
          },
          cache: 'no-cache'
        });
        
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const result = await response.json();
        console.log('✅ ROI by channel fetched successfully:', result.length, 'channels');
        setData(result);
      } catch (error) {
        console.error('❌ Failed to fetch ROI by channel data:', error);
        if (error instanceof Error) {
          console.error('Error details:', {
            message: error.message,
            name: error.name,
            stack: error.stack
          });
        }
        setData([
          { channel: 'Facebook', roi: 2.4, spend: 35000, revenue: 84000 },
          { channel: 'Google Search', roi: 2.4, spend: 40000, revenue: 96000 },
          { channel: 'Instagram', roi: 2.4, spend: 25000, revenue: 60000 },
          { channel: 'LinkedIn', roi: 2.4, spend: 15000, revenue: 36000 },
          { channel: 'Twitter', roi: 2.4, spend: 10000, revenue: 24000 },
        ]);
      } finally {
        setIsLoading(false);
      }
    };

    fetchData();
  }, []);

  return {
    data,
    isLoading,
  };
}

// Spend contribution data hook
export function useSpendContributionData() {
  const [data, setData] = useState<SpendContributionData[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await fetch('http://localhost:5001/api/analytics/spend-contribution');
        const result = await response.json();
        setData(result);
      } catch (error) {
        console.error('Failed to fetch spend contribution data:', error);
        setData([
          { channel: 'Facebook', spend: 35000, percentage: 28, revenue: 84000, conversions: 2800, conversionShare: 25, spendShare: 28 },
          { channel: 'Google Search', spend: 40000, percentage: 32, revenue: 96000, conversions: 3500, conversionShare: 32, spendShare: 32 },
          { channel: 'Instagram', spend: 25000, percentage: 20, revenue: 60000, conversions: 2200, conversionShare: 20, spendShare: 20 },
          { channel: 'LinkedIn', spend: 15000, percentage: 12, revenue: 36000, conversions: 1300, conversionShare: 12, spendShare: 12 },
          { channel: 'Twitter', spend: 10000, percentage: 8, revenue: 24000, conversions: 1200, conversionShare: 11, spendShare: 8 },
        ]);
      } finally {
        setIsLoading(false);
      }
    };

    fetchData();
  }, []);

  return {
    data,
    isLoading,
  };
}

// Channel dynamics data hook
export function useChannelDynamicsData(channel: string) {
  const [data, setData] = useState<ChannelDynamicsData[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const timestamp = new Date().getTime();
        const response = await fetch(`http://localhost:5001/api/analytics/channel-dynamics/${channel}?t=${timestamp}`, {
          method: 'GET',
          headers: {
            'Accept': 'application/json',
            'Content-Type': 'application/json',
          },
          cache: 'no-cache'
        });
        
        if (!response.ok) {
          throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        const result = await response.json();
        console.log(`✅ Channel dynamics for ${channel} fetched successfully:`, result.length, 'points');
        setData(result);
      } catch (error) {
        console.error(`❌ Failed to fetch channel dynamics data for ${channel}:`, error);
        if (error instanceof Error) {
          console.error('Error details:', {
            message: error.message,
            name: error.name,
            stack: error.stack
          });
        }
        setData(Array.from({ length: 30 }, (_, i) => {
          const date = new Date();
          date.setDate(date.getDate() - (29 - i));
          return {
            date: date.toISOString().split('T')[0],
            spend: Math.random() * 2000 + 1000,
            impressions: Math.random() * 100000 + 50000,
            clicks: Math.random() * 3000 + 1500,
            conversions: Math.random() * 200 + 100,
            cpa: Math.random() * 20 + 5,
            cpl: Math.random() * 8 + 2,
            cpc: Math.random() * 2 + 0.5,
            ctr: Math.random() * 0.05 + 0.01,
          };
        }));
      } finally {
        setIsLoading(false);
      }
    };

    fetchData();
  }, [channel]);

  return {
    data,
    isLoading,
  };
}

// Adstock data hook
export function useAdstockData(channel: string) {
  const [data, setData] = useState<AdstockData[]>([]);
  const [parameters, setParameters] = useState<AdstockParameters>({ decayRate: 0.7, halfLife: 0.8, maxEffect: 2.4 });
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await fetch(`http://localhost:5001/api/analytics/adstock/${channel}`);
        const result = await response.json();
        setData(result.curve);
        setParameters(result.parameters);
      } catch (error) {
        console.error('Failed to fetch adstock data:', error);
        // Fallback to generated curve
        const curve: AdstockData[] = Array.from({ length: 100 }, (_, i) => ({
          x: i,
          y: Math.max(0, 1 - Math.exp(-i * 0.05)) * Math.exp(-i * 0.01),
        }));
        setData(curve);
      } finally {
        setIsLoading(false);
      }
    };

    fetchData();
  }, [channel]);

  return {
    data,
    parameters,
    isLoading,
  };
}