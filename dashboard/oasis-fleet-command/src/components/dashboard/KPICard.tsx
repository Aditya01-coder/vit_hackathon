import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { LucideIcon, ArrowUpRight, ArrowDownRight } from 'lucide-react';
import { cn } from '@/lib/utils';

interface KPICardProps {
  title: string;
  value: string | number;
  icon: LucideIcon;
  trend?: {
    value: string;
    isPositive: boolean;
  };
  description?: string;
  className?: string;
}

export function KPICard({ title, value, icon: Icon, trend, description, className }: KPICardProps) {
  return (
    <Card className={cn("bg-zinc-900 border-zinc-800 shadow-sm transition-all hover:border-zinc-700", className)}>
      <CardHeader className="flex flex-row items-center justify-between pb-2 space-y-0">
        <CardTitle className="text-sm font-medium text-zinc-400 tracking-tight">{title}</CardTitle>
        <div className="p-2 bg-zinc-800 rounded-md">
          <Icon className="w-4 h-4 text-orange-500" />
        </div>
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-bold text-zinc-100 tracking-tight">{value}</div>
        {(trend || description) && (
          <div className="flex items-center gap-2 mt-1">
            {trend && (
              <span className={cn(
                "text-xs font-medium flex items-center gap-0.5",
                trend.isPositive ? "text-green-500" : "text-red-500"
              )}>
                {trend.isPositive ? <ArrowUpRight className="w-3 h-3" /> : <ArrowDownRight className="w-3 h-3" />}
                {trend.value}
              </span>
            )}
            {description && (
              <span className="text-xs text-zinc-500">{description}</span>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
