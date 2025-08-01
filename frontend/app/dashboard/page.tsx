import DashboardLayout from '@/components/layouts/dashboard-layout';
import DashboardHeader from '@/components/dashboard/dashboard-header';
import AnalyticsSummary from '@/components/dashboard/analytics-summary';
import ConversionTrend from '@/components/dashboard/charts/conversion-trend';
import SpendPerChannel from '@/components/dashboard/charts/spend-per-channel';
import EfficiencyMetrics from '@/components/dashboard/charts/efficiency-metrics';
import ROIByChannel from '@/components/dashboard/charts/roi-by-channel';
import SpendContribution from '@/components/dashboard/charts/spend-contribution';
import ChannelDynamics from '@/components/dashboard/charts/channel-dynamics';
import AdstockVisualization from '@/components/dashboard/charts/adstock-visualization';

export default function DashboardPage() {
  return (
    <DashboardLayout>
      <div className="space-y-6">
        <DashboardHeader />
        <AnalyticsSummary />
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <ConversionTrend />
          <SpendPerChannel />
        </div>
        
        <EfficiencyMetrics />
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <ROIByChannel />
          <SpendContribution />
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <ChannelDynamics />
          <AdstockVisualization />
        </div>
      </div>
    </DashboardLayout>
  );
}