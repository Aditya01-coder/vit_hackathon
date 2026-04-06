import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Sidebar } from './components/layout/Sidebar';
import { TopBar } from './components/layout/TopBar';
import Dashboard from './pages/Dashboard';
import { Toaster } from '@/components/ui/sonner';

const queryClient = new QueryClient();

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <div className="flex min-h-screen bg-zinc-950 text-zinc-100 font-sans selection:bg-orange-500/30 selection:text-orange-200">
          <Sidebar />
          <div className="flex-1 flex flex-col">
            <TopBar />
            <main className="flex-1 overflow-y-auto">
              <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/missions" element={<Dashboard />} />
                <Route path="/models" element={<Dashboard />} />
                <Route path="/alerts" element={<Dashboard />} />
                <Route path="/analytics" element={<Dashboard />} />
              </Routes>
            </main>
          </div>
        </div>
        <Toaster position="top-right" theme="dark" />
      </Router>
    </QueryClientProvider>
  );
}

