"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { TableHeader, TableRow, TableHead, TableBody, TableCell, Table } from "@/components/ui/table";
import { 
  ResponsiveContainer, 
  PieChart, 
  Pie, 
  Cell, 
  Tooltip, 
  Legend 
} from "recharts";
import { useSpendContributionData } from "@/hooks/use-dashboard-data";

export default function SpendContribution() {
  const { data, isLoading } = useSpendContributionData();

  const COLORS = [
    'hsl(var(--chart-1))',
    'hsl(var(--chart-2))',
    'hsl(var(--chart-3))',
    'hsl(var(--chart-4))',
    'hsl(var(--chart-5))',
  ];

  const renderCustomizedLabel = ({ cx, cy, midAngle, innerRadius, outerRadius, percent }: any) => {
    const RADIAN = Math.PI / 180;
    const radius = innerRadius + (outerRadius - innerRadius) * 0.5;
    const x = cx + radius * Math.cos(-midAngle * RADIAN);
    const y = cy + radius * Math.sin(-midAngle * RADIAN);

    return (
      <text 
        x={x} 
        y={y} 
        fill="hsl(var(--card-foreground))" 
        textAnchor={x > cx ? 'start' : 'end'} 
        dominantBaseline="central"
        fontSize={12}
      >
        {`${((percent || 0) * 100).toFixed(0)}%`}
      </text>
    );
  };

  const customTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-popover border border-border p-3 rounded-md shadow-md">
          <p className="font-medium text-sm">{payload[0].name}</p>
          <p className="text-sm mt-1">Spend: ${(payload[0].value || 0).toLocaleString()}</p>
          <p className="text-sm">Share: {payload[0].payload.percentage}%</p>
        </div>
      );
    }
    return null;
  };

  return (
    <Card className="border-0 shadow-sm">
      <CardHeader className="pb-2">
        <CardTitle className="text-base font-semibold">Spend Share vs Contribution Share</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="flex flex-col lg:flex-row h-[250px]">
          <div className="w-full lg:w-1/2 h-full">
            {isLoading ? (
              <div className="h-full w-full flex items-center justify-center">
                <p className="text-muted-foreground">Loading data...</p>
              </div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  {/* comment */}
                  <Pie
                    data={data}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={renderCustomizedLabel}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="spend"
                  >
                    {data.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip content={customTooltip} />
                  <Legend 
                    verticalAlign="bottom" 
                    height={36}
                    formatter={(value) => <span className="text-xs">{value}</span>}
                  />
                </PieChart>
              </ResponsiveContainer>
            )}
          </div>
          <div className="w-full lg:w-1/2 h-full overflow-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead className="w-[120px]">Channel</TableHead>
                  <TableHead className="text-right">Spend Share</TableHead>
                  <TableHead className="text-right">Conversion Share</TableHead>
                  {/* <TableHead className="text-right">Efficiency</TableHead> */}
                </TableRow>
              </TableHeader>
              <TableBody>
                {isLoading ? (
                  <TableRow>
                    <TableCell colSpan={4} className="text-center py-4">
                      Loading data...
                    </TableCell>
                  </TableRow>
                ) : (
                  data.map((row) => (
                    <TableRow key={row.channel}>
                      {/* comment */}
                      <TableCell className="font-medium">{row.channel}</TableCell>
                      <TableCell className="text-right">{row.percentage}%</TableCell>
                      <TableCell className="text-right">{row.conversionShare}%</TableCell>
                      {/* <TableCell className="text-right">
                        <span 
                          className={
                            row.efficiency > 1 
                              ? "text-emerald-500" 
                              : row.efficiency < 1 
                              ? "text-rose-500" 
                              : "text-muted-foreground"
                          }
                        >
                          {(row.efficiency || 0).toFixed(2)}
                        </span>
                      </TableCell> */}
                      {/* <TableCell className="font-medium">-</TableCell>
                      <TableCell className="text-right">-%</TableCell>
                      <TableCell className="text-right">-%</TableCell>
                      <TableCell className="text-right">
                        -
                      </TableCell> */}
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}