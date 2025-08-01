"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { 
  BarChart3Icon, 
  LayoutDashboardIcon, 
  SlidersHorizontalIcon, 
  LogOutIcon,
  PieChartIcon,
  CalendarIcon,
  SettingsIcon,
  HelpCircleIcon
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Separator } from "@/components/ui/separator";
import { useToast } from "@/hooks/use-toast";
import { ThemeToggle } from "@/components/theme-toggle";

export default function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const { toast } = useToast();

  const handleLogout = () => {
    localStorage.removeItem("isAuthenticated");
    toast({
      title: "Logged out successfully",
      description: "You have been logged out of your account",
    });
    router.push("/");
  };

  const links = [
    {
      name: "Dashboard",
      href: "/dashboard",
      icon: LayoutDashboardIcon,
    },
    // comment
    {
      name: "Budget Optimizer",
      href: "/optimizer",
      icon: SlidersHorizontalIcon,
    },
    // {
    //   name: "Reports",
    //   href: "#",
    //   icon: BarChart3Icon,
    //   disabled: true,
    // },
    // {
    //   name: "Campaigns",
    //   href: "#",
    //   icon: PieChartIcon,
    //   disabled: true,
    // },
    // {
    //   name: "Calendar",
    //   href: "#",
    //   icon: CalendarIcon,
    //   disabled: true,
    // },
  ];

  const bottomLinks = [
    {
      name: "Settings",
      href: "#",
      icon: SettingsIcon,
      disabled: true,
    },
    // {
    //   name: "Help & Resources",
    //   href: "#",
    //   icon: HelpCircleIcon,
    //   disabled: true,
    // },
  ];

  return (
    <div className="hidden md:flex flex-col w-64 bg-card border-r h-full">
      <div className="flex items-center justify-between p-6">
        <div className="flex items-center gap-2">
          <div className="bg-primary p-1 rounded">
            <BarChart3Icon className="h-5 w-5 text-primary-foreground" />
          </div>
          <h1 className="font-bold text-lg">Levent AI</h1>
        </div>
        <ThemeToggle />
      </div>
      
      <div className="flex-1 py-4 flex flex-col gap-0.5">
        {links.map((link) => (
          <Link 
            key={link.name} 
            href={link.href}
          >
            <Button
              variant="ghost"
              className={cn(
                "w-full justify-start rounded-none h-11 px-6",
                pathname === link.href ? "bg-accent" : "",
              )}
            >
              <link.icon className="mr-3 h-4 w-4" />
              {link.name}
            </Button>
          </Link>
        ))}
      </div>
      
      <Separator />
      
      <div className="py-4 flex flex-col gap-0.5">
        {bottomLinks.map((link) => (
          <Link 
            key={link.name} 
            href={link.disabled ? "#" : link.href}
            onClick={(e) => {
              if (link.disabled) {
                e.preventDefault();
                toast({
                  title: "Feature coming soon",
                  description: "This feature is not available in the current version",
                });
              }
            }}
          >
            <Button
              variant="ghost"
              className={cn(
                "w-full justify-start rounded-none h-11 px-6",
                pathname === link.href ? "bg-accent" : "",
                link.disabled ? "opacity-50 cursor-not-allowed" : ""
              )}
            >
              <link.icon className="mr-3 h-4 w-4" />
              {link.name}
            </Button>
          </Link>
        ))}
      </div>
      
      <div className="p-4 mt-auto">
        <Button 
          variant="outline" 
          className="w-full justify-start"
          onClick={handleLogout}
        >
          <LogOutIcon className="mr-3 h-4 w-4" />
          Log Out
        </Button>
      </div>
    </div>
  );
}