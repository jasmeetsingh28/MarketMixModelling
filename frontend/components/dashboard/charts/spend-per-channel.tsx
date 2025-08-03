"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { 
  ResponsiveContainer, 
  AreaChart, 
  Area, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend 
} from "recharts";
import { useSpendPerChannelData } from "@/hooks/use-dashboard-data";

export default function SpendPerChannel() {
  const { data, isLoading } = useSpendPerChannelData();

  const customTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      let total = 0;
      payload.forEach((entry: any) => {
        total += (entry.value || 0);
      });
      
      return (
        <div className="bg-popover border border-border p-3 rounded-md shadow-md">
          <p className="font-medium text-sm">{label}</p>
          <div className="mt-1">
            {payload.map((entry: any, index: number) => (
              <p key={`item-${index}`} className="text-sm" style={{ color: entry.color }}>
                {entry.name}: ${(entry.value || 0).toLocaleString()}
              </p>
            ))}
            <div className="h-px bg-border my-1"></div>
            <p className="text-sm font-medium">Total: ${total.toLocaleString()}</p>
          </div>
        </div>
      );
    }
    return null;
  };

  return (
    <Card className="border-0 shadow-sm">
      <CardHeader className="pb-2">
        <CardTitle className="text-base font-semibold">Spend per Channel Over Time</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="h-[250px] w-full">
          {isLoading ? (
            <div className="h-full w-full flex items-center justify-center">
              <p className="text-muted-foreground">Loading data...</p>
            </div>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart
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
                  tickFormatter={(value) => `$${value / 1000}k`}
                />
                <Tooltip content={customTooltip} />
                <Legend />
                {/* comment */}
                <Area 
                  type="monotone" 
                  dataKey="facebook" 
                  name="Facebook" 
                  stackId="1"
                  stroke="hsl(var(--chart-1))" 
                  fill="hsl(var(--chart-1))" 
                />
                <Area 
                  type="monotone" 
                  dataKey="google" 
                  name="Google Search" 
                  stackId="1"
                  stroke="hsl(var(--chart-2))" 
                  fill="hsl(var(--chart-2))" 
                />
                <Area 
                  type="monotone" 
                  dataKey="instagram" 
                  name="Instagram" 
                  stackId="1"
                  stroke="hsl(var(--chart-3))" 
                  fill="hsl(var(--chart-3))" 
                />
                <Area 
                  type="monotone" 
                  dataKey="youtube" 
                  name="YouTube" 
                  stackId="1"
                  stroke="hsl(var(--chart-4))" 
                  fill="hsl(var(--chart-4))" 
                />
                <Area 
                  type="monotone" 
                  dataKey="tv" 
                  name="TV" 
                  stackId="1"
                  stroke="hsl(var(--chart-5))" 
                  fill="hsl(var(--chart-5))" 
                />
                <Area 
                  type="monotone" 
                  dataKey="ooh" 
                  name="OOH" 
                  stackId="1"
                  stroke="hsl(var(--chart-1))" 
                  fill="hsl(var(--chart-1))" 
                  fillOpacity={0.6}
                />
                <Area 
                  type="monotone" 
                  dataKey="papermedia" 
                  name="Paper Media" 
                  stackId="1"
                  stroke="hsl(var(--chart-2))" 
                  fill="hsl(var(--chart-2))" 
                  fillOpacity={0.6}
                />
              </AreaChart>
            </ResponsiveContainer>
          )}
        </div>
      </CardContent>
    </Card>
  );
}