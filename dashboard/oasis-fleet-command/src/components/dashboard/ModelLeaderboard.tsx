import {
  ColumnDef,
  flexRender,
  getCoreRowModel,
  useReactTable,
} from '@tanstack/react-table';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';
import { Badge } from '@/components/ui/badge';
import { Model } from '@/types';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { cn } from '@/lib/utils';

const columns: ColumnDef<Model>[] = [
  {
    accessorKey: 'name',
    header: 'Model Name',
    cell: ({ row }) => (
      <div className="flex flex-col">
        <span className="text-sm font-bold text-zinc-100">{row.getValue('name')}</span>
        <span className="text-[10px] text-zinc-500 font-mono uppercase tracking-widest">{row.original.version}</span>
      </div>
    ),
  },
  {
    accessorKey: 'latency',
    header: 'Latency',
    cell: ({ row }) => {
      const latency = row.getValue('latency') as number;
      return (
        <span className={cn(
          "text-sm font-mono",
          latency < 40 ? "text-green-500" : latency < 50 ? "text-orange-500" : "text-red-500"
        )}>
          {latency}ms
        </span>
      );
    },
  },
  {
    accessorKey: 'mAP',
    header: 'mAP Accuracy',
    cell: ({ row }) => (
      <span className="text-sm font-mono text-zinc-300">{(row.getValue('mAP') as number).toFixed(2)}</span>
    ),
  },
  {
    accessorKey: 'iou',
    header: 'IoU Score',
    cell: ({ row }) => {
      const iou = row.getValue('iou') as number;
      return (
        <Badge
          variant="outline"
          className={cn(
            "text-[10px] font-bold border",
            iou > 0.8 ? "bg-green-500/10 text-green-500 border-green-500/20" : "bg-orange-500/10 text-orange-500 border-orange-500/20"
          )}
        >
          {iou.toFixed(2)}
        </Badge>
      );
    },
  },
];

interface ModelLeaderboardProps {
  data: Model[];
  className?: string;
}

export function ModelLeaderboard({ data, className }: ModelLeaderboardProps) {
  const table = useReactTable({
    data,
    columns,
    getCoreRowModel: getCoreRowModel(),
  });

  return (
    <Card className={cn("bg-zinc-900 border-zinc-800", className)}>
      <CardHeader className="pb-4">
        <CardTitle className="text-lg font-bold text-zinc-100 tracking-tight">Model Leaderboard</CardTitle>
        <CardDescription className="text-zinc-500 text-xs">Performance benchmarks for Digital Brain weights</CardDescription>
      </CardHeader>
      <CardContent>
        <div className="rounded-md border border-zinc-800 overflow-hidden">
          <Table>
            <TableHeader className="bg-zinc-950">
              {table.getHeaderGroups().map((headerGroup) => (
                <TableRow key={headerGroup.id} className="border-zinc-800 hover:bg-transparent">
                  {headerGroup.headers.map((header) => (
                    <TableHead key={header.id} className="text-zinc-500 text-[10px] uppercase tracking-wider font-bold h-10">
                      {header.isPlaceholder
                        ? null
                        : flexRender(
                            header.column.columnDef.header,
                            header.getContext()
                          )}
                    </TableHead>
                  ))}
                </TableRow>
              ))}
            </TableHeader>
            <TableBody>
              {table.getRowModel().rows.map((row) => (
                <TableRow
                  key={row.id}
                  className="border-zinc-800 hover:bg-zinc-800/50 transition-colors"
                >
                  {row.getVisibleCells().map((cell) => (
                    <TableCell key={cell.id} className="py-3">
                      {flexRender(cell.column.columnDef.cell, cell.getContext())}
                    </TableCell>
                  ))}
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      </CardContent>
    </Card>
  );
}
