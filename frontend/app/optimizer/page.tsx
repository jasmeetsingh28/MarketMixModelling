import DashboardLayout from '@/components/layouts/dashboard-layout';
import OptimizerInputs from '@/components/optimizer/optimizer-inputs';
import OptimizerResults from '@/components/optimizer/optimizer-results';

export default function OptimizerPage() {
  return (
    <DashboardLayout>
      <div className="py-6">
        <div className="mb-6">
          <h1 className="text-2xl font-bold tracking-tight">Budget Optimizer</h1>
          <p className="text-muted-foreground">
            Optimize your marketing budget allocation across channels
          </p>
        </div>
        
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          <div className="lg:col-span-1">
            <OptimizerInputs />
          </div>
          <div className="lg:col-span-3">
            <OptimizerResults />
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}