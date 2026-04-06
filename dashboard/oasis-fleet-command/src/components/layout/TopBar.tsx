import { Search, Bell, ShieldCheck, Plus, RefreshCcw } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';

export function TopBar() {
  return (
    <header className="h-16 border-b border-zinc-800 bg-zinc-950 flex items-center justify-between px-8 sticky top-0 z-10">
      <div className="flex items-center gap-6 flex-1 max-w-xl">
        <div className="relative w-full">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-zinc-500" />
          <Input
            placeholder="Search missions, vehicles, or logs..."
            className="pl-10 bg-zinc-900/50 border-zinc-800 focus:border-orange-500 transition-all text-sm h-9"
          />
        </div>
      </div>

      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2 px-3 py-1.5 bg-green-500/10 border border-green-500/20 rounded-full">
          <ShieldCheck className="w-4 h-4 text-green-500" />
          <span className="text-xs font-medium text-green-500">System Ready</span>
        </div>

        <div className="h-4 w-px bg-zinc-800 mx-2" />

        <Button variant="ghost" size="icon" className="text-zinc-400 hover:text-zinc-100 relative">
          <Bell className="w-5 h-5" />
          <span className="absolute top-2 right-2 w-2 h-2 bg-orange-600 rounded-full border-2 border-zinc-950" />
        </Button>

        <Button variant="ghost" size="icon" className="text-zinc-400 hover:text-zinc-100">
          <RefreshCcw className="w-5 h-5" />
        </Button>

        <Button className="bg-orange-600 hover:bg-orange-700 text-white gap-2 h-9 px-4 font-medium">
          <Plus className="w-4 h-4" />
          Deploy Mission
        </Button>
      </div>
    </header>
  );
}
