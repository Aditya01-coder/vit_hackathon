import { LayoutDashboard, Rocket, ShieldAlert, BarChart3, Settings, LogOut, Cpu } from 'lucide-react';
import { NavLink } from 'react-router-dom';
import { cn } from '@/lib/utils';

const navItems = [
  { icon: LayoutDashboard, label: 'Overview', path: '/' },
  { icon: Rocket, label: 'Missions', path: '/missions' },
  { icon: Cpu, label: 'Models', path: '/models' },
  { icon: ShieldAlert, label: 'Alerts', path: '/alerts' },
  { icon: BarChart3, label: 'Analytics', path: '/analytics' },
];

export function Sidebar() {
  return (
    <aside className="w-64 bg-zinc-950 border-r border-zinc-800 flex flex-col h-screen sticky top-0">
      <div className="p-6 flex items-center gap-3">
        <div className="w-8 h-8 bg-orange-600 rounded flex items-center justify-center">
          <Rocket className="text-white w-5 h-5" />
        </div>
        <h1 className="text-xl font-bold text-zinc-100 tracking-tight">OASIS</h1>
      </div>

      <nav className="flex-1 px-4 py-4 space-y-1">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) =>
              cn(
                "flex items-center gap-3 px-3 py-2 rounded-md text-sm font-medium transition-colors",
                isActive
                  ? "bg-orange-600/10 text-orange-500"
                  : "text-zinc-400 hover:text-zinc-100 hover:bg-zinc-900"
              )
            }
          >
            <item.icon className="w-4 h-4" />
            {item.label}
          </NavLink>
        ))}
      </nav>

      <div className="p-4 border-t border-zinc-800 space-y-1">
        <button className="flex items-center gap-3 px-3 py-2 w-full text-sm font-medium text-zinc-400 hover:text-zinc-100 hover:bg-zinc-900 rounded-md transition-colors">
          <Settings className="w-4 h-4" />
          Settings
        </button>
        <button className="flex items-center gap-3 px-3 py-2 w-full text-sm font-medium text-zinc-400 hover:text-red-400 hover:bg-red-950/20 rounded-md transition-colors">
          <LogOut className="w-4 h-4" />
          Logout
        </button>
      </div>

      <div className="p-6 bg-zinc-900/50">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-full bg-zinc-800 border border-zinc-700 flex items-center justify-center text-xs font-bold text-zinc-300">
            ROC
          </div>
          <div className="flex flex-col">
            <span className="text-xs font-semibold text-zinc-200">Commander</span>
            <span className="text-[10px] text-zinc-500 uppercase tracking-wider">OASIS-SOP-001</span>
          </div>
        </div>
      </div>
    </aside>
  );
}
