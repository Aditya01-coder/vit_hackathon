import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Activity, ShieldAlert, Zap, Target, Rocket } from 'lucide-react';
import { KPICard } from '@/components/dashboard/KPICard';
import { TelemetryChart } from '@/components/dashboard/TelemetryChart';
import { AlertsTable } from '@/components/dashboard/AlertsTable';
import { ModelLeaderboard } from '@/components/dashboard/ModelLeaderboard';
import { MOCK_MISSIONS, MOCK_ALERTS, MOCK_MODELS, generateTelemetry } from '@/services/mockData';
import { MissionDeployModal } from '@/components/dashboard/MissionDeployModal';
import { Button } from '@/components/ui/button';

import { MissionAssistant } from '@/components/dashboard/MissionAssistant';
import { Badge } from '@/components/ui/badge';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';

export default function Dashboard() {
  const [isDeployModalOpen, setIsDeployModalOpen] = useState(false);

  const { data: missions } = useQuery({
    queryKey: ['missions'],
    queryFn: () => Promise.resolve(MOCK_MISSIONS),
  });

  const { data: alerts } = useQuery({
    queryKey: ['alerts'],
    queryFn: () => Promise.resolve(MOCK_ALERTS),
  });

  const { data: models } = useQuery({
    queryKey: ['models'],
    queryFn: () => Promise.resolve(MOCK_MODELS),
  });

  const activeMission = missions?.find(m => m.status === 'Active');
  const telemetry = activeMission ? generateTelemetry(activeMission.id) : [];

  return (
    <div className="p-8 space-y-8 animate-in fade-in duration-500">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold text-zinc-100 tracking-tight">Fleet Overview</h2>
          <p className="text-zinc-500 text-sm mt-1">Real-time telemetry and mission status for autonomous UGV fleet.</p>
        </div>
        <div className="flex items-center gap-3">
          <Button
            onClick={() => setIsDeployModalOpen(true)}
            className="bg-orange-600 hover:bg-orange-700 text-white font-bold h-10 px-6"
          >
            <Rocket className="w-4 h-4 mr-2" />
            New Mission
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <KPICard
          title="Mission Success"
          value="98.2%"
          icon={Target}
          trend={{ value: "+2.4%", isPositive: true }}
          description="Last 30 days"
        />
        <KPICard
          title="Fleet Health"
          value="12/12"
          icon={Activity}
          description="All vehicles operational"
        />
        <KPICard
          title="Avg Latency"
          value="34ms"
          icon={Zap}
          trend={{ value: "-4ms", isPositive: true }}
          description="Inference speed"
        />
        <KPICard
          title="Active Alerts"
          value={alerts?.length || 0}
          icon={ShieldAlert}
          className={alerts?.length ? "border-red-500/50" : ""}
          description="Requires ROC attention"
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        <div className="lg:col-span-3 space-y-6">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2">
              <TelemetryChart
                data={telemetry}
                title="Live Inference Speed"
                description={activeMission ? `Monitoring ${activeMission.vehicleId} on ${activeMission.terrain}` : "No active mission"}
                className="bg-zinc-900 border-zinc-800"
              />
            </div>
            <div>
              <AlertsTable
                data={alerts || []}
                className="h-full"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 gap-6">
            <ModelLeaderboard
              data={models || []}
              className="bg-zinc-900 border-zinc-800"
            />
          </div>
        </div>

        <div className="space-y-6">
          {activeMission && (
            <Card className="bg-zinc-900 border-zinc-800">
              <CardHeader className="pb-4">
                <CardTitle className="text-sm font-bold text-zinc-100 flex items-center justify-between">
                  Active Mission
                  <Badge className="bg-green-500/10 text-green-500 border-green-500/20 text-[10px]">LIVE</Badge>
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex justify-between items-center">
                  <span className="text-xs text-zinc-500">Vehicle ID</span>
                  <span className="text-xs font-bold text-zinc-100">{activeMission.vehicleId}</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-xs text-zinc-500">Terrain</span>
                  <span className="text-xs font-bold text-zinc-100">{activeMission.terrain}</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-xs text-zinc-500">Weather</span>
                  <span className="text-xs font-bold text-zinc-100">{activeMission.weather}</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-xs text-zinc-500">Light</span>
                  <span className="text-xs font-bold text-zinc-100">{activeMission.light}</span>
                </div>
                <div className="pt-4 border-t border-zinc-800">
                  <div className="flex justify-between items-center mb-2">
                    <span className="text-xs text-zinc-500">Battery</span>
                    <span className="text-xs font-bold text-zinc-100">78%</span>
                  </div>
                  <div className="w-full h-1.5 bg-zinc-800 rounded-full overflow-hidden">
                    <div className="h-full bg-green-500 w-[78%]" />
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
          <MissionAssistant />
        </div>
      </div>

      <MissionDeployModal
        open={isDeployModalOpen}
        onOpenChange={setIsDeployModalOpen}
      />
    </div>
  );
}

