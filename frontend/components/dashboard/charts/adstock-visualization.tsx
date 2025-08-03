"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Separator } from "@/components/ui/separator";
import { HelpCircleIcon } from "lucide-react";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";
import { 
  ResponsiveContainer, 
  LineChart, 
  Line, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip as RechartTooltip
} from "recharts";
import { useAdstockData } from "@/hooks/use-dashboard-data";

export default function AdstockVisualization() {
  const [selectedChannel, setSelectedChannel] = useState("facebook");
  const { data, parameters, isLoading } = useAdstockData(selectedChannel);

  const channels = [
    { value: "facebook", label: "Facebook" },
    { value: "google", label: "Google Search" },
    { value: "instagram", label: "Instagram" },
    { value: "youtube", label: "YouTube" },
    { value: "tv", label: "TV" },
    { value: "ooh", label: "OOH" },
    { value: "paper", label: "Paper Media" },
  ];

  const customTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-popover border border-border p-3 rounded-md shadow-md">
          <p className="font-medium text-sm">Day {label}</p>
          <p className="text-sm mt-1" style={{ color: "hsl(var(--chart-1))" }}>
            Adstock Effect: {(payload[0].value || 0).toFixed(2)}
          </p>
        </div>
      );
    }
    return null;
  };

  return (
    <Card className="border-0 shadow-sm">
      <CardHeader className="pb-2">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between">
          <div className="flex items-center">
            <CardTitle className="text-base font-semibold">Adstock Decay Visualization</CardTitle>
            {/* comment */}
            {/* <TooltipProvider>
              <Tooltip>
                <TooltipTrigger asChild>
                  <HelpCircleIcon className="h-4 w-4 text-muted-foreground ml-2" />
                </TooltipTrigger>
                <TooltipContent>
                  <p className="max-w-xs">
                    Adstock modeling simulates how marketing effects carry over time. 
                    A higher decay rate means effects fade quickly, while a higher max effect 
                    indicates stronger initial impact.
                  </p>
                </TooltipContent>
              </Tooltip>
            </TooltipProvider> */}
          </div>
          <Select value={selectedChannel} onValueChange={setSelectedChannel}>
            <SelectTrigger className="w-[130px] mt-2 sm:mt-0">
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
        </div>
      </CardHeader>
      <CardContent>
        {isLoading ? (
          <div className="h-[250px] w-full flex items-center justify-center">
            <p className="text-muted-foreground">Loading data...</p>
          </div>
        ) : (
          <div className="space-y-4">
            {parameters && parameters.decayRate !== undefined && parameters.maxEffect !== undefined && (
              <div className="flex flex-col md:flex-row md:items-center justify-between">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <p className="text-sm text-muted-foreground">Decay Rate</p>
                    <p className="text-lg font-medium">{(parameters.decayRate || 0).toFixed(2)}</p>
                  </div>
                  <div>
                    <p className="text-sm text-muted-foreground">Max Effect</p>
                    <p className="text-lg font-medium">{(parameters.maxEffect || 0).toFixed(2)}</p>
                  </div>
                </div>
                <div className="mt-4 md:mt-0">
                  <p className="text-sm text-muted-foreground">Half-Life (Days)</p>
                  <p className="text-lg font-medium">{parameters.halfLife || 0} days</p>
                </div>
              </div>
            )}
            
            <Separator />
            
            <div className="h-[180px] w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart
                  data={data}
                  margin={{ top: 5, right: 20, left: 5, bottom: 5 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                  <XAxis 
                    dataKey="day" 
                    stroke="hsl(var(--muted-foreground))" 
                    fontSize={12}
                    tickLine={false}
                    label={{
                      value: "Days After Impression",
                      position: "insideBottom",
                      offset: -5,
                      fill: "hsl(var(--muted-foreground))",
                      fontSize: 10
                    }}
                  />
                  <YAxis 
                    stroke="hsl(var(--muted-foreground))" 
                    fontSize={12}
                    tickLine={false}
                    domain={[0, 1]}
                    label={{
                      value: "Effect Strength",
                      angle: -90,
                      position: "insideLeft",
                      offset: 10,
                      fill: "hsl(var(--muted-foreground))",
                      fontSize: 10
                    }}
                  />
                  <RechartTooltip content={customTooltip} />
                  <Line 
                    type="monotone" 
                    dataKey="effect" 
                    stroke="hsl(var(--chart-1))" 
                    strokeWidth={2}
                    dot={{ r: 1 }}
                    activeDot={{ r: 4 }}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}