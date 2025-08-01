"use client";

import { ArrowDownIcon, ArrowUpIcon, DollarSignIcon, BarChart4Icon, UserCheckIcon, TrendingUpIcon } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useDashboardData } from "@/hooks/use-dashboard-data";
import { cn } from "@/lib/utils";

export default function AnalyticsSummary() {
  const { summaryData, isLoading } = useDashboardData();
  
  const cards = [
    {
      title: "Total Spend",
      value: isLoading ? "Loading..." : `$${summaryData.totalSpend.toLocaleString()}`,
      change: summaryData.spendChange,
      icon: DollarSignIcon,
    },
    {
      title: "Total Impressions",
      value: isLoading ? "Loading..." : `${(summaryData.totalImpressions / 1000000).toFixed(1)}M`,
      change: summaryData.impressionsChange,
      icon: BarChart4Icon,
    },
    {
      title: "Total Conversions",
      value: isLoading ? "Loading..." : summaryData.totalConversions.toLocaleString(),
      change: summaryData.conversionsChange,
      icon: UserCheckIcon,
    },
    {
      title: "Average ROI",
      value: isLoading ? "Loading..." : `${summaryData.averageROI.toFixed(1)}x`,
      change: summaryData.roiChange,
      icon: TrendingUpIcon,
    },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      {cards.map((card) => (
        <Card key={card.title} className="border-0 shadow-sm">
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium">{card.title}</CardTitle>
            <card.icon className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{card.value}</div>
            {/* comment */}
            <div className="flex items-center pt-1">
              {card.change > 0 ? (
                <ArrowUpIcon className="h-4 w-4 text-emerald-500 mr-1" />
              ) : (
                <ArrowDownIcon className="h-4 w-4 text-rose-500 mr-1" />
              )}
              <span
                className={cn(
                  "text-xs font-medium",
                  card.change > 0 ? "text-emerald-500" : "text-rose-500"
                )}
              >
                {Math.abs(card.change)}%
              </span>
              <span className="text-xs text-muted-foreground ml-1">from previous period</span>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}