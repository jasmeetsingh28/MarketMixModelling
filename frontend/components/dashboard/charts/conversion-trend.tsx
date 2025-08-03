"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { 
  ResponsiveContainer, 
  LineChart, 
  Line, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend 
} from "recharts";
import { useConversionTrendData } from "@/hooks/use-dashboard-data";

export default function ConversionTrend() {
  const [activeTab, setActiveTab] = useState("conversions");
  const { data: apiData, isLoading } = useConversionTrendData();
  
  // Test with hardcoded data to isolate the issue
  const testData = [
    { date: "2022-01-02", conversions: 391602, conversionRate: 4.07, revenue: 1592774.9 },
    { date: "2022-01-09", conversions: 510066, conversionRate: 3.41, revenue: 1739102.77 },
    { date: "2022-01-16", conversions: 529097, conversionRate: 3.71, revenue: 1963776.05 },
  ];
  
  // Use test data for now to debug
  const data = testData;
  
  // Debug logging
  console.log("ConversionTrend Debug:", { 
    isLoading, 
    dataLength: data?.length, 
    firstItem: data?.[0],
    activeTab 
  });

  const customTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-popover border border-border p-3 rounded-md shadow-md">
          <p className="font-medium text-sm">{label}</p>
          <div className="mt-1">
            {payload.map((entry: any, index: number) => (
              <p key={`item-${index}`} className="text-sm" style={{ color: entry.color }}>
                {entry.name}: {
                  entry.dataKey === "conversionRate" 
                    ? `${(entry.value || 0).toFixed(2)}%`
                    : (entry.value || 0).toLocaleString()
                }
              </p>
            ))}
          </div>
        </div>
      );
    }
    return null;
  };

  return (
    <Card className="border-0 shadow-sm">
      <CardHeader className="pb-2">
        <div className="flex items-center justify-between">
          <CardTitle className="text-base font-semibold">Weekly Conversion Trend</CardTitle>
          <Tabs value={activeTab} onValueChange={setActiveTab} className="w-auto">
            <TabsList className="h-8">
              <TabsTrigger className="text-xs px-3" value="conversions">Conversions</TabsTrigger>
              <TabsTrigger className="text-xs px-3" value="cpa">Conversion Rate</TabsTrigger>
            </TabsList>
          </Tabs>
        </div>
      </CardHeader>
      <CardContent>
        <div className="h-[250px] w-full">
          {false ? (
            <div className="h-full w-full flex items-center justify-center">
              <p className="text-muted-foreground">Loading data...</p>
            </div>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <LineChart
                data={data}
                margin={{ top: 5, right: 20, left: 5, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                <XAxis 
                  dataKey="date" 
                  stroke="hsl(var(--muted-foreground))" 
                  fontSize={12}
                  tickLine={false}
                />
                <YAxis 
                  stroke="hsl(var(--muted-foreground))" 
                  fontSize={12}
                  tickLine={false}
                  tickFormatter={(value) => 
                    activeTab === "conversions" 
                      ? value.toLocaleString() 
                      : `${(value || 0).toFixed(1)}%`
                  }
                />
                <Tooltip content={customTooltip} />
                <Legend />
                {/* comment */}
                {activeTab === "conversions" ? (
                  <Line 
                    type="monotone" 
                    dataKey="conversions" 
                    name="Total Conversions" 
                    stroke="hsl(var(--chart-1))" 
                    strokeWidth={2}
                    dot={false}
                  />
                ) : (
                  <Line 
                    type="monotone" 
                    dataKey="conversionRate" 
                    name="Conversion Rate %" 
                    stroke="hsl(var(--chart-3))" 
                    strokeWidth={2}
                    dot={false}
                  />
                )}
              </LineChart>
            </ResponsiveContainer>
          )}
        </div>
      </CardContent>
    </Card>
  );
}