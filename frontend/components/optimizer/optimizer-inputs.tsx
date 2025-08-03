"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Slider } from "@/components/ui/slider";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Button } from "@/components/ui/button";
import { HelpCircleIcon, RefreshCwIcon } from "lucide-react";
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from "@/components/ui/tooltip";
import { Separator } from "@/components/ui/separator";
import { useToast } from "@/hooks/use-toast";

export default function OptimizerInputs() {
  const [isLoading, setIsLoading] = useState(false);
  const [budget, setBudget] = useState(50000);
  const [timeHorizon, setTimeHorizon] = useState("3");
  const [channelConstraints, setChannelConstraints] = useState({
    facebook: { min: 100, max: 5000, weight: 1 },
    google: { min: 100, max: 5000, weight: 1 },
    instagram: { min: 100, max: 5000, weight: 1 },
    linkedin: { min: 100, max: 5000, weight: 1 },
    twitter: { min: 100, max: 5000, weight: 1 },
  });
  const { toast } = useToast();

  const channels = [
    { id: "facebook", name: "Facebook" },
    { id: "google", name: "Google Ads" },
    { id: "instagram", name: "Instagram" },
    { id: "linkedin", name: "LinkedIn" },
    { id: "twitter", name: "Twitter" },
  ];

  const timeOptions = [
    { value: "1", label: "1 Month" },
    { value: "3", label: "3 Months" },
    { value: "6", label: "6 Months" },
    { value: "12", label: "12 Months" },
  ];

  const handleBudgetChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = parseInt(e.target.value.replace(/,/g, ""), 10);
    if (!isNaN(value)) {
      setBudget(value);
    }
  };

  const handleMinChange = (channel: string, value: string) => {
    const numValue = parseInt(value, 10);
    if (!isNaN(numValue)) {
      setChannelConstraints({
        ...channelConstraints,
        [channel]: {
          ...channelConstraints[channel as keyof typeof channelConstraints],
          min: numValue,
        },
      });
    }
  };

  const handleMaxChange = (channel: string, value: string) => {
    const numValue = parseInt(value, 10);
    if (!isNaN(numValue)) {
      setChannelConstraints({
        ...channelConstraints,
        [channel]: {
          ...channelConstraints[channel as keyof typeof channelConstraints],
          max: numValue,
        },
      });
    }
  };

  const handleWeightChange = (channel: string, value: number[]) => {
    setChannelConstraints({
      ...channelConstraints,
      [channel]: {
        ...channelConstraints[channel as keyof typeof channelConstraints],
        weight: value[0],
      },
    });
  };

  const handleOptimize = async () => {
    setIsLoading(true);
    
    try {
      const response = await fetch('http://localhost:5001/api/optimization/run', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          budget,
          timeHorizon: parseInt(timeHorizon),
          channelConstraints,
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to run optimization');
      }

      const result = await response.json();
      
      // Trigger optimization complete event
      window.dispatchEvent(new CustomEvent('optimization-complete', { detail: result }));
      
      toast({
        title: "Optimization Complete",
        description: "Budget allocation has been optimized",
      });
    } catch (error) {
      toast({
        title: "Optimization Failed",
        description: "Failed to optimize budget allocation",
        variant: "destructive",
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Card className="h-full border-0 shadow-sm">
      <CardHeader className="pb-2">
        <div className="flex items-center">
          <CardTitle className="text-base font-semibold">Optimization Parameters</CardTitle>
          <TooltipProvider>
            <Tooltip>
              <TooltipTrigger asChild>
                <HelpCircleIcon className="h-4 w-4 text-muted-foreground ml-2" />
              </TooltipTrigger>
              <TooltipContent>
                <p className="max-w-xs">Adjust budget parameters and channel constraints to optimize your marketing spend</p>
              </TooltipContent>
            </Tooltip>
          </TooltipProvider>
        </div>
      </CardHeader>
      <CardContent className="space-y-6">
        <div className="space-y-4">
          <div>
            <Label htmlFor="total-budget">Total Budget ($)</Label>
            <Input
              id="total-budget"
              value={budget.toLocaleString()}
              onChange={handleBudgetChange}
              className="mt-1"
            />
          </div>
          
          <div>
            <Label htmlFor="time-horizon">Time Horizon</Label>
            <Select value={timeHorizon} onValueChange={setTimeHorizon}>
              <SelectTrigger id="time-horizon" className="mt-1">
                <SelectValue placeholder="Select time horizon" />
              </SelectTrigger>
              <SelectContent>
                {timeOptions.map((option) => (
                  <SelectItem key={option.value} value={option.value}>
                    {option.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </div>
        
        <Separator />
        
        <div className="space-y-6">
          <h3 className="text-sm font-semibold">Channel Constraints</h3>
          
          {channels.map((channel) => {
            const constraints = channelConstraints[channel.id as keyof typeof channelConstraints];
            
            return (
              <div key={channel.id} className="space-y-2">
                <div className="flex items-center justify-between">
                  <h4 className="text-sm font-medium">{channel.name}</h4>
                  {/* <span className="text-xs text-muted-foreground">
                    Weight: {constraints.weight.toFixed(1)}x
                  </span> */}
                </div>
                
                <div className="flex gap-4 mb-2">
                  <div className="w-1/2">
                    <Label htmlFor={`${channel.id}-min`} className="text-xs">Min Budget ($)</Label>
                    <Input
                      id={`${channel.id}-min`}
                      value={constraints.min.toLocaleString()}
                      onChange={(e) => handleMinChange(channel.id, e.target.value.replace(/,/g, ""))}
                      className="mt-1"
                    />
                  </div>
                  <div className="w-1/2">
                    <Label htmlFor={`${channel.id}-max`} className="text-xs">Max Budget ($)</Label>
                    <Input
                      id={`${channel.id}-max`}
                      value={constraints.max.toLocaleString()}
                      onChange={(e) => handleMaxChange(channel.id, e.target.value.replace(/,/g, ""))}
                      className="mt-1"
                    />
                  </div>
                </div>
{/*                 
                <div>
                  <div className="flex items-center justify-between">
                    <Label htmlFor={`${channel.id}-weight`} className="text-xs">Channel Weight (Priority)</Label>
                  </div>
                  <Slider
                    id={`${channel.id}-weight`}
                    defaultValue={[constraints.weight]}
                    max={2}
                    min={0.1}
                    step={0.1}
                    onValueChange={(value) => handleWeightChange(channel.id, value)}
                    className="mt-2"
                  />
                  <div className="flex justify-between text-xs text-muted-foreground mt-1">
                    <span>Lower</span>
                    <span>Higher</span>
                  </div>
                </div> */}
              </div>
            );
          })}
        </div>
        
        <div className="pt-4">
          <Button className="w-full" onClick={handleOptimize} disabled={isLoading}>
            {isLoading ? (
              <>
                <RefreshCwIcon className="mr-2 h-4 w-4 animate-spin" />
                Optimizing...
              </>
            ) : (
              "Optimize Budget"
            )}
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}