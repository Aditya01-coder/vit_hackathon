import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import * as z from 'zod';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from '@/components/ui/form';
import { Input } from '@/components/ui/input';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { TerrainType, WeatherType, LightLevel } from '@/types';
import { toast } from 'sonner';

const formSchema = z.object({
  vehicleId: z.string().min(2, 'Vehicle ID is required'),
  terrain: z.enum(['Open field', 'Dense ground clutter', 'Rocky field', 'Mixed']),
  weather: z.enum(['Clear', 'Overcast', 'Sandstorm']),
  light: z.enum(['Dawn', 'Noon', 'Dusk']),
  modelId: z.string().min(1, 'Model selection is required'),
});

interface MissionDeployModalProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function MissionDeployModal({ open, onOpenChange }: MissionDeployModalProps) {
  const form = useForm<z.infer<typeof formSchema>>({
    resolver: zodResolver(formSchema),
    defaultValues: {
      vehicleId: '',
      terrain: 'Open field',
      weather: 'Clear',
      light: 'Noon',
      modelId: '1',
    },
  });

  function onSubmit(values: z.infer<typeof formSchema>) {
    console.log(values);
    toast.success('Mission Deployed Successfully', {
      description: `Vehicle ${values.vehicleId} is now in Staging.`,
    });
    onOpenChange(false);
    form.reset();
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="bg-zinc-950 border-zinc-800 sm:max-w-[425px]">
        <DialogHeader>
          <DialogTitle className="text-xl font-bold text-zinc-100">Deploy New Mission</DialogTitle>
          <DialogDescription className="text-zinc-500 text-sm">
            Configure environmental variables and select the optimal Digital Brain weights.
          </DialogDescription>
        </DialogHeader>
        <Form {...form}>
          <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4 py-4">
            <FormField
              control={form.control}
              name="vehicleId"
              render={({ field }) => (
                <FormItem>
                  <FormLabel className="text-zinc-400 text-xs uppercase font-bold tracking-wider">Vehicle ID</FormLabel>
                  <FormControl>
                    <Input placeholder="e.g. UGV-Delta" {...field} className="bg-zinc-900 border-zinc-800 text-zinc-100" />
                  </FormControl>
                  <FormMessage className="text-red-500 text-[10px]" />
                </FormItem>
              )}
            />
            <div className="grid grid-cols-2 gap-4">
              <FormField
                control={form.control}
                name="terrain"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel className="text-zinc-400 text-xs uppercase font-bold tracking-wider">Terrain</FormLabel>
                    <Select onValueChange={field.onChange} defaultValue={field.value}>
                      <FormControl>
                        <SelectTrigger className="bg-zinc-900 border-zinc-800 text-zinc-100">
                          <SelectValue placeholder="Select terrain" />
                        </SelectTrigger>
                      </FormControl>
                      <SelectContent className="bg-zinc-900 border-zinc-800 text-zinc-100">
                        <SelectItem value="Open field">Open Field</SelectItem>
                        <SelectItem value="Dense ground clutter">Dense Clutter</SelectItem>
                        <SelectItem value="Rocky field">Rocky Field</SelectItem>
                        <SelectItem value="Mixed">Mixed</SelectItem>
                      </SelectContent>
                    </Select>
                    <FormMessage className="text-red-500 text-[10px]" />
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="weather"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel className="text-zinc-400 text-xs uppercase font-bold tracking-wider">Weather</FormLabel>
                    <Select onValueChange={field.onChange} defaultValue={field.value}>
                      <FormControl>
                        <SelectTrigger className="bg-zinc-900 border-zinc-800 text-zinc-100">
                          <SelectValue placeholder="Select weather" />
                        </SelectTrigger>
                      </FormControl>
                      <SelectContent className="bg-zinc-900 border-zinc-800 text-zinc-100">
                        <SelectItem value="Clear">Clear</SelectItem>
                        <SelectItem value="Overcast">Overcast</SelectItem>
                        <SelectItem value="Sandstorm">Sandstorm</SelectItem>
                      </SelectContent>
                    </Select>
                    <FormMessage className="text-red-500 text-[10px]" />
                  </FormItem>
                )}
              />
            </div>
            <FormField
              control={form.control}
              name="modelId"
              render={({ field }) => (
                <FormItem>
                  <FormLabel className="text-zinc-400 text-xs uppercase font-bold tracking-wider">Digital Brain Weights</FormLabel>
                  <Select onValueChange={field.onChange} defaultValue={field.value}>
                    <FormControl>
                      <SelectTrigger className="bg-zinc-900 border-zinc-800 text-zinc-100">
                        <SelectValue placeholder="Select model" />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContent className="bg-zinc-900 border-zinc-800 text-zinc-100">
                      <SelectItem value="1">OASIS-V1 (Stable)</SelectItem>
                      <SelectItem value="2">OASIS-V2-BETA (High Accuracy)</SelectItem>
                      <SelectItem value="3">OASIS-LITE (Low Latency)</SelectItem>
                    </SelectContent>
                  </Select>
                  <FormMessage className="text-red-500 text-[10px]" />
                </FormItem>
              )}
            />
            <DialogFooter className="pt-4">
              <Button type="submit" className="w-full bg-orange-600 hover:bg-orange-700 text-white font-bold uppercase tracking-widest text-xs h-11">
                Initiate Deployment
              </Button>
            </DialogFooter>
          </form>
        </Form>
      </DialogContent>
    </Dialog>
  );
}
