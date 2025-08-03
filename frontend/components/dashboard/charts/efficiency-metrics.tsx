"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { TableHeader, TableRow, TableHead, TableBody, TableCell, Table } from "@/components/ui/table";
import { 
  ArrowDownIcon, 
  ArrowUpIcon, 
  ArrowRightIcon,
  HelpCircleIcon
} from "lucide-react";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";
import { cn } from "@/lib/utils";
import { useEfficiencyMetricsData } from "@/hooks/use-dashboard-data";

export default function EfficiencyMetrics() {
  const { data, isLoading } = useEfficiencyMetricsData();

  const metrics = [
    { 
      id: "roas", 
      name: "ROAS", 
      description: "Return on Ad Spend - revenue generated per dollar spent" 
    },
    { 
      id: "cpa", 
      name: "CPA", 
      description: "Cost Per Acquisition - average cost to acquire a customer" 
    },
    { 
      id: "cpl", 
      name: "CPL", 
      description: "Cost Per Lead - average cost to generate a lead" 
    },
    { 
      id: "cpc", 
      name: "CPC", 
      description: "Cost Per Click - average cost per click" 
    },
  ];

  const formatChange = (value: number) => {
    if (value === 0) return <ArrowRightIcon className="h-4 w-4 text-muted-foreground" />;
    return value > 0 ? (
      <ArrowUpIcon className="h-4 w-4 text-emerald-500" />
    ) : (
      <ArrowDownIcon className="h-4 w-4 text-rose-500" />
    );
  };

  const formatValue = (metric: string, value: number) => {
    if (metric === "roas") return `${(value || 0).toFixed(1)}x`;
    return `$${(value || 0).toFixed(2)}`;
  };

  return (
    <Card className="border-0 shadow-sm">
      <CardHeader className="pb-2">
        <div className="flex items-center">
          <CardTitle className="text-base font-semibold">Efficiency Metrics by Channel</CardTitle>
          {/* <TooltipProvider>
            <Tooltip>
              <TooltipTrigger asChild>
                <HelpCircleIcon className="h-4 w-4 text-muted-foreground ml-2" />
              </TooltipTrigger>
              <TooltipContent>
                <p className="max-w-xs">Compare key performance metrics across channels</p>
              </TooltipContent>
            </Tooltip>
          </TooltipProvider> */}
        </div>
      </CardHeader>
      <CardContent>
        <div className="rounded-md border">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="w-[150px]">Channel</TableHead>
                {metrics.map((metric) => (
                  <TableHead key={metric.id} className="text-center">{metric.name}
                    {/* <div className="flex items-center justify-center">
                      {metric.name}
                      <TooltipProvider>
                        <Tooltip>
                          <TooltipTrigger asChild>
                            <HelpCircleIcon className="h-3 w-3 text-muted-foreground ml-1" />
                          </TooltipTrigger>
                          <TooltipContent>
                            <p>{metric.description}</p>
                          </TooltipContent>
                        </Tooltip>
                      </TooltipProvider>
                    </div> */}
                  </TableHead>
                ))}
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading ? (
                <TableRow>
                  <TableCell colSpan={5} className="text-center py-4">
                    Loading data...
                  </TableCell>
                </TableRow>
              ) : (
                data.map((row) => (
                  <TableRow key={row.channel}>
                    <TableCell className="font-medium">{row.channel}</TableCell>
                    {metrics.map((metric) => (
                      <TableCell key={`${row.channel}-${metric.id}`} className="text-center">
                        <div className="flex items-center justify-center space-x-2">
                          {/* comment */}
                          <span>{formatValue(metric.id, row[metric.id as keyof typeof row] as number)}</span>
                          <span>
                            {formatChange(row[`${metric.id}_change` as keyof typeof row] as number)}
                          </span>
                        </div>
                      </TableCell>
                    ))}
                  </TableRow>
                ))
              )}
            </TableBody>
          </Table>
        </div>
      </CardContent>
    </Card>
  );
}