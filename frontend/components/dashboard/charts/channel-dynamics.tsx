"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { 
  ResponsiveContainer, 
  LineChart, 
  Line, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend,
  ReferenceLine
} from "recharts";
import { useChannelDynamicsData } from "@/hooks/use-dashboard-data";

export default function ChannelDynamics() {
  const [selectedChannel, setSelectedChannel] = useState("facebook");
  const [selectedMetric, setSelectedMetric] = useState("revenue");
  const { data, isLoading } = useChannelDynamicsData(selectedChannel);

  const channels = [
    { value: "facebook", label: "Facebook" },
    { value: "google", label: "Google Search" },
    { value: "instagram", label: "Instagram" },
    { value: "youtube", label: "YouTube" },
    { value: "tv", label: "TV" },
    { value: "ooh", label: "OOH" },
    { value: "paper", label: "Paper Media" },
  ];

  const metrics = [
    { value: "revenue", label: "Revenue" },
    { value: "conversions", label: "Conversions" },
    { value: "roi", label: "ROI" },
    { value: "cpa", label: "CPA" },
    { value: "efficiency", label: "Efficiency" },
  ];

  const metricConfig = {
    revenue: { 
      color: "hsl(var(--chart-1))", 
      formatter: (value: number) => `$${(value || 0).toLocaleString()}`,
      threshold: 10000
    },
    conversions: { 
      color: "hsl(var(--chart-2))", 
      formatter: (value: number) => `${(value || 0).toLocaleString()}`,
      threshold: 100
    },
    roi: { 
      color: "hsl(var(--chart-3))", 
      formatter: (value: number) => `${(value || 0).toFixed(2)}x`,
      threshold: 2.0
    },
    cpa: { 
      color: "hsl(var(--chart-4))", 
      formatter: (value: number) => `$${(value || 0).toFixed(2)}`,
      threshold: 10
    },
    efficiency: { 
      color: "hsl(var(--chart-5))", 
      formatter: (value: number) => `${((value || 0) * 100).toFixed(1)}%`,
      threshold: 0.5
    },
  };

  const customTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      const config = metricConfig[selectedMetric as keyof typeof metricConfig];
      const data = payload[0].payload;
      return (
        <div className="bg-popover border border-border p-3 rounded-md shadow-md">
          <p className="font-medium text-sm">Spend: ${data.spend.toLocaleString()}</p>
          <p className="text-sm mt-1" style={{ color: config.color }}>
            {selectedMetric.charAt(0).toUpperCase() + selectedMetric.slice(1)}: {config.formatter(payload[0].value)}
          </p>
          {selectedMetric === 'revenue' && (
            <p className="text-sm text-muted-foreground">
              ROI: {data.roi.toFixed(2)}x | CPA: ${data.cpa.toFixed(2)}
            </p>
          )}
          {selectedMetric === 'conversions' && (
            <p className="text-sm text-muted-foreground">
              Revenue: ${data.revenue.toLocaleString()} | Efficiency: {(data.efficiency * 100).toFixed(1)}%
            </p>
          )}
        </div>
      );
    }
    return null;
  };

  return (
    <Card className="border-0 shadow-sm">
      <CardHeader className="pb-2">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between">
          <CardTitle className="text-base font-semibold">Response Curve</CardTitle>
          <div className="flex items-center space-x-2 mt-2 sm:mt-0">
            <Select value={selectedChannel} onValueChange={setSelectedChannel}>
              <SelectTrigger className="w-[130px]">
                <SelectValue placeholder="Select channel" />
              </SelectTrigger>
              <SelectContent>
                {channels.map((channel) => (
                  <SelectItem key={channel.value} value={channel.value}>
                    {channel.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
            <Select value={selectedMetric} onValueChange={setSelectedMetric}>
              <SelectTrigger className="w-[100px]">
                <SelectValue placeholder="Select metric" />
              </SelectTrigger>
              <SelectContent>
                {metrics.map((metric) => (
                  <SelectItem key={metric.value} value={metric.value}>
                    {metric.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <div className="h-[250px] w-full">
          {isLoading ? (
            <div className="h-full w-full flex items-center justify-center">
              <p className="text-muted-foreground">Loading data...</p>
            </div>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <LineChart
                data={data}
                margin={{ top: 5, right: 20, left: 80, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                <XAxis 
                  dataKey="spend" 
                  stroke="hsl(var(--muted-foreground))" 
                  fontSize={12}
                  tickLine={false}
                  tickFormatter={(value) => `$${(value || 0).toLocaleString()}`}
                />
                <YAxis 
                  stroke="hsl(var(--muted-foreground))" 
                  fontSize={12}
                  tickLine={false}
                  tickFormatter={(value) => {
                    if (selectedMetric === 'revenue') return `$${(value || 0).toLocaleString()}`;
                    if (selectedMetric === 'conversions') return (value || 0).toLocaleString();
                    if (selectedMetric === 'roi') return `${(value || 0).toFixed(1)}x`;
                    if (selectedMetric === 'cpa') return `$${(value || 0).toFixed(0)}`;
                    if (selectedMetric === 'efficiency') return `${((value || 0) * 100).toFixed(0)}%`;
                    return value;
                  }}
                />
                <Tooltip content={customTooltip} />
                <ReferenceLine 
                  y={metricConfig[selectedMetric as keyof typeof metricConfig].threshold} 
                  stroke="hsl(var(--muted-foreground))"
                  strokeDasharray="3 3"
                  label={{
                    value: "Target",
                    position: "insideBottomRight",
                    fill: "hsl(var(--muted-foreground))",
                    fontSize: 10
                  }}
                />
                <Line 
                  type="monotone" 
                  dataKey={selectedMetric} 
                  name={selectedMetric.charAt(0).toUpperCase() + selectedMetric.slice(1)}
                  stroke={metricConfig[selectedMetric as keyof typeof metricConfig].color}
                  strokeWidth={2}
                  dot={{ r: 2 }}
                  activeDot={{ r: 4 }}
                />
              </LineChart>
            </ResponsiveContainer>
          )}
        </div>
      </CardContent>
    </Card>
  );
}