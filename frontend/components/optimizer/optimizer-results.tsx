"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { 
  ResponsiveContainer, 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip,
  Cell,
  PieChart,
  Pie,
  Legend,
  LineChart,
  Line
} from "recharts";
import { useOptimizationResults } from "@/hooks/use-optimization-results";

export default function OptimizerResults() {
  const { data, isLoading } = useOptimizationResults();

  const customBarTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-popover border border-border p-3 rounded-md shadow-md">
          <p className="font-medium text-sm">{label}</p>
          <div className="mt-1">
            <p className="text-sm" style={{ color: "hsl(var(--chart-1))" }}>
              Current: ${payload[0].value.toLocaleString()}
            </p>
            <p className="text-sm" style={{ color: "hsl(var(--chart-2))" }}>
              Optimized: ${payload[1].value.toLocaleString()}
            </p>
          </div>
        </div>
      );
    }
    return null;
  };

  const customPieTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-popover border border-border p-3 rounded-md shadow-md">
          <p className="font-medium text-sm">{payload[0].name}</p>
          <p className="text-sm mt-1">
            {payload[0].value.toFixed(1)}% ({payload[0].payload.rawValue})
          </p>
        </div>
      );
    }
    return null;
  };

  const customLineTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-popover border border-border p-3 rounded-md shadow-md">
          <p className="font-medium text-sm">{`Month ${label}`}</p>
          <div className="mt-1">
            <p className="text-sm" style={{ color: "hsl(var(--chart-1))" }}>
              Current: {payload[0].value.toLocaleString()} conversions
            </p>
            <p className="text-sm" style={{ color: "hsl(var(--chart-2))" }}>
              Optimized: {payload[1].value.toLocaleString()} conversions
            </p>
          </div>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Optimization Results</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Card>
              <CardContent className="pt-6">
                <p className="text-sm text-muted-foreground">Expected Conversions</p>
                <div className="flex items-center gap-2 mt-1">
                  <p className="text-2xl font-semibold">{data?.performanceMetrics?.expectedConversions?.toLocaleString()}</p>
                  {/* <Badge variant="outline" className="text-xs">
                    +{data?.metrics?.conversionLift}%
                  </Badge> */}
                </div>
              </CardContent>
            </Card>
            
            <Card>
              <CardContent className="pt-6">
                <p className="text-sm text-muted-foreground">Expected ROI</p>
                <div className="flex items-center gap-2 mt-1">
                  <p className="text-2xl font-semibold">{data?.performanceMetrics?.expectedROI?.toFixed(1)}x</p>
                  {/* <Badge variant="outline" className="text-xs">
                    +{data?.metrics?.roiLift}%
                  </Badge> */}
                </div>
              </CardContent>
            </Card>
            
            <Card>
              <CardContent className="pt-6">
                <p className="text-sm text-muted-foreground">Expected Revenue</p>
                <div className="flex items-center gap-2 mt-1">
                  <p className="text-2xl font-semibold">${data?.performanceMetrics?.expectedRevenue?.toLocaleString()}</p>
                  {/* <Badge variant="outline" className="text-xs">
                    -{data?.metrics?.cpaReduction}%
                  </Badge> */}
                </div>
              </CardContent>
            </Card>
            
            <Card>
              <CardContent className="pt-6">
                <p className="text-sm text-muted-foreground">Total Budget</p>
                <p className="text-2xl font-semibold mt-1">${data?.totalBudget?.toLocaleString()}</p>
              </CardContent>
            </Card>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Spend Comparison (Optimized vs. Current)</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="h-[400px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={data?.channelComparison}
                layout="vertical"
                margin={{ top: 20, right: 30, left: 80, bottom: 20 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                <XAxis 
                  type="number" 
                  stroke="hsl(var(--muted-foreground))" 
                  fontSize={12}
                  tickLine={false}
                  tickFormatter={(value) => `$${value / 1000}k`}
                />
                <YAxis 
                  type="category"
                  dataKey="channel" 
                  stroke="hsl(var(--muted-foreground))" 
                  fontSize={12}
                  tickLine={false}
                  width={80}
                />
                <Tooltip content={customBarTooltip} />
                <Bar dataKey="current" fill="hsl(var(--chart-1))" name="Current Budget" />
                <Bar dataKey="optimized" fill="hsl(var(--chart-2))" name="Optimized Budget" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Percentage Budget Allocation</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-1 gap-8">
            <div>
              <p className="text-sm font-medium text-center mb-4">Current Allocation</p>
              <div className="h-[350px]">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={data?.currentAllocation}
                      cx="50%"
                      cy="50%"
                      innerRadius={80}
                      outerRadius={120}
                      fill="#8884d8"
                      paddingAngle={2}
                      dataKey="value"
                      nameKey="name"
                      label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(1)}%`}
                      labelLine={false}
                    >
                      {data?.currentAllocation?.map((entry: any, index: number) => (
                        <Cell 
                          key={`cell-${index}`} 
                          fill={`hsl(var(--chart-${(index % 5) + 1}))`} 
                        />
                      ))}
                    </Pie>
                    <Tooltip content={customPieTooltip} />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>
            
            <div>
              <p className="text-sm font-medium text-center mb-4">Optimized Allocation</p>
              <div className="h-[350px]">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={data?.optimizedAllocation}
                      cx="50%"
                      cy="50%"
                      innerRadius={80}
                      outerRadius={120}
                      fill="#8884d8"
                      paddingAngle={2}
                      dataKey="value"
                      nameKey="name"
                      label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(1)}%`}
                      labelLine={false}
                    >
                      {data?.optimizedAllocation?.map((entry: any, index: number) => (
                        <Cell 
                          key={`cell-${index}`} 
                          fill={`hsl(var(--chart-${(index % 5) + 1}))`} 
                        />
                      ))}
                    </Pie>
                    <Tooltip content={customPieTooltip} />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* <Card>
        <CardHeader>
          <CardTitle className="text-lg">Projected Timeline</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="h-[400px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart
                data={data?.projectedTimeline}
                margin={{ top: 20, right: 30, left: 20, bottom: 20 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                <XAxis 
                  dataKey="month" 
                  stroke="hsl(var(--muted-foreground))" 
                  fontSize={12}
                  tickLine={false}
                />
                <YAxis 
                  stroke="hsl(var(--muted-foreground))" 
                  fontSize={12}
                  tickLine={false}
                />
                <Tooltip content={customLineTooltip} />
                <Legend />
                <Line 
                  type="monotone" 
                  dataKey="current" 
                  name="Current Plan"
                  stroke="hsl(var(--chart-1))" 
                  strokeWidth={2}
                  dot={{ r: 4 }}
                />
                <Line 
                  type="monotone" 
                  dataKey="optimized" 
                  name="Optimized Plan"
                  stroke="hsl(var(--chart-2))" 
                  strokeWidth={2}
                  dot={{ r: 4 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </CardContent>
      </Card> */}
    </div>
  );
}