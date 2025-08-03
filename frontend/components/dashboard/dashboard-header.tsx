"use client";

import { useState } from "react";
import { CalendarIcon, FilterIcon, RefreshCwIcon } from "lucide-react";
import { format } from "date-fns";
import { DateRange } from "react-day-picker";
import { Button } from "@/components/ui/button";
import { Calendar } from "@/components/ui/calendar";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Separator } from "@/components/ui/separator";
import { cn } from "@/lib/utils";
import { useToast } from "@/hooks/use-toast";

export default function DashboardHeader() {
  const [isLoading, setIsLoading] = useState(false);
  const [date, setDate] = useState<DateRange | undefined>({
    from: new Date(Date.now() - 30 * 24 * 60 * 60 * 1000),
    to: new Date(),
  });
  const [datePreset, setDatePreset] = useState("30");
  const [selectedChannels, setSelectedChannels] = useState<string[]>(["all"]);
  const { toast } = useToast();

  const channels = [
    { value: "all", label: "All Channels" },
    { value: "facebook", label: "Facebook" },
    { value: "google", label: "Google Ads" },
    { value: "instagram", label: "Instagram" },
    { value: "linkedin", label: "LinkedIn" },
    { value: "twitter", label: "Twitter" },
  ];

  const handleDatePresetChange = (value: string) => {
    setDatePreset(value);
    const now = new Date();
    let fromDate;

    switch (value) {
      case "7":
        fromDate = new Date(now.getTime() - 7 * 24 * 60 * 60 * 1000);
        break;
      case "30":
        fromDate = new Date(now.getTime() - 30 * 24 * 60 * 60 * 1000);
        break;
      case "90":
        fromDate = new Date(now.getTime() - 90 * 24 * 60 * 60 * 1000);
        break;
      default:
        return;
    }

    setDate({ from: fromDate, to: now });
  };

  const handleChannelSelect = (channel: string) => {
    if (channel === "all") {
      setSelectedChannels(["all"]);
    } else {
      const newSelectedChannels = selectedChannels.includes("all")
        ? [channel]
        : selectedChannels.includes(channel)
        ? selectedChannels.filter(c => c !== channel)
        : [...selectedChannels, channel];
        
      setSelectedChannels(newSelectedChannels.length ? newSelectedChannels : ["all"]);
    }
  };

  const handleSubmit = async () => {
    setIsLoading(true);
    
    try {
      // Trigger dashboard refresh event
      window.dispatchEvent(new CustomEvent('dashboard-data-updated', { 
        detail: {
          dateFrom: date?.from,
          dateTo: date?.to,
          channels: selectedChannels.includes("all") ? [] : selectedChannels,
        }
      }));
      
      // Simulate loading time
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      toast({
        title: "Dashboard updated",
        description: "Analytics data has been refreshed successfully",
      });
    } catch (error) {
      toast({
        title: "Error updating dashboard",
        description: "Failed to refresh analytics data",
        variant: "destructive",
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="bg-card rounded-lg shadow-sm border p-6">
      <div className="flex flex-col md:flex-row gap-4 md:items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Marketing Analytics</h1>
          <p className="text-muted-foreground">
            Track and analyze your marketing performance
          </p>
        </div>
        
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="flex items-center gap-2">
            {/* Date Range Selector */}
            <Select value={datePreset} onValueChange={handleDatePresetChange}>
              <SelectTrigger className="w-[130px]">
                <SelectValue placeholder="Select range" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="7">Last 7 days</SelectItem>
                <SelectItem value="30">Last 30 days</SelectItem>
                <SelectItem value="90">Last 90 days</SelectItem>
                <SelectItem value="custom">Custom range</SelectItem>
              </SelectContent>
            </Select>
            
            <Popover>
              <PopoverTrigger asChild>
                <Button
                  variant="outline"
                  className={cn(
                    "justify-start text-left font-normal w-[220px]",
                    !date && "text-muted-foreground"
                  )}
                >
                  <CalendarIcon className="mr-2 h-4 w-4" />
                  {date?.from ? (
                    date.to ? (
                      <>
                        {format(date.from, "LLL dd, y")} -{" "}
                        {format(date.to, "LLL dd, y")}
                      </>
                    ) : (
                      format(date.from, "LLL dd, y")
                    )
                  ) : (
                    <span>Pick a date</span>
                  )}
                </Button>
              </PopoverTrigger>
              <PopoverContent className="w-auto p-0" align="start">
                <Calendar
                  initialFocus
                  mode="range"
                  defaultMonth={date?.from}
                  selected={date}
                  onSelect={setDate}
                  numberOfMonths={2}
                />
              </PopoverContent>
            </Popover>
          </div>
          
          <Separator className="block sm:hidden" />
          
          <div className="flex items-center gap-2">
            {/* Channel Filter */}
            <Popover>
              <PopoverTrigger asChild>
                <Button variant="outline" className="w-[160px]">
                  <FilterIcon className="mr-2 h-4 w-4" />
                  Channels
                </Button>
              </PopoverTrigger>
              <PopoverContent className="w-[200px] p-0">
                <div className="p-2">
                  {channels.map((channel) => (
                    <div 
                      key={channel.value} 
                      className="flex items-center px-2 py-1.5 hover:bg-accent rounded-md cursor-pointer"
                      onClick={() => handleChannelSelect(channel.value)}
                    >
                      <div 
                        className={cn(
                          "w-4 h-4 rounded mr-2 border flex items-center justify-center",
                          selectedChannels.includes(channel.value) 
                            ? "bg-primary border-primary" 
                            : "border-input"
                        )}
                      >
                        {selectedChannels.includes(channel.value) && (
                          <span className="text-primary-foreground text-xs">✓</span>
                        )}
                      </div>
                      <span>{channel.label}</span>
                    </div>
                  ))}
                </div>
              </PopoverContent>
            </Popover>
            
            <Button onClick={handleSubmit} disabled={isLoading}>
              {isLoading ? (
                <>
                  <RefreshCwIcon className="mr-2 h-4 w-4 animate-spin" />
                  Updating...
                </>
              ) : (
                "Update Dashboard"
              )}
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}