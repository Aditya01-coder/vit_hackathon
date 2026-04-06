import {
  ColumnDef,
  flexRender,
  getCoreRowModel,
  useReactTable,
  getPaginationRowModel,
  getSortedRowModel,
  SortingState,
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
import { Alert } from '@/types';
import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { cn } from '@/lib/utils';

const columns: ColumnDef<Alert>[] = [
  {
    accessorKey: 'timestamp',
    header: 'Timestamp',
    cell: ({ row }) => (
      <span className="text-xs text-zinc-500 font-mono">
        {new Date(row.getValue('timestamp')).toLocaleTimeString()}
      </span>
    ),
  },
  {
    accessorKey: 'type',
    header: 'Alert Type',
    cell: ({ row }) => (
      <span className="text-sm font-medium text-zinc-200">{row.getValue('type')}</span>
    ),
  },
  {
    accessorKey: 'severity',
    header: 'Severity',
    cell: ({ row }) => {
      const severity = row.getValue('severity') as string;
      return (
        <Badge
          variant="outline"
          className={cn(
            "text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 border",
            severity === 'High' ? "bg-red-500/10 text-red-500 border-red-500/20" :
            severity === 'Medium' ? "bg-orange-500/10 text-orange-500 border-orange-500/20" :
            "bg-blue-500/10 text-blue-500 border-blue-500/20"
          )}
        >
          {severity}
        </Badge>
      );
    },
  },
  {
    accessorKey: 'message',
    header: 'Message',
    cell: ({ row }) => (
      <span className="text-xs text-zinc-400 line-clamp-1">{row.getValue('message')}</span>
    ),
  },
];

interface AlertsTableProps {
  data: Alert[];
  className?: string;
}

export function AlertsTable({ data, className }: AlertsTableProps) {
  const [sorting, setSorting] = useState<SortingState>([]);

  const table = useReactTable({
    data,
    columns,
    getCoreRowModel: getCoreRowModel(),
    getPaginationRowModel: getPaginationRowModel(),
    onSortingChange: setSorting,
    getSortedRowModel: getSortedRowModel(),
    state: {
      sorting,
    },
  });

  return (
    <Card className={cn("bg-zinc-900 border-zinc-800", className)}>
      <CardHeader className="pb-4">
        <CardTitle className="text-lg font-bold text-zinc-100 tracking-tight">Active Alerts</CardTitle>
        <CardDescription className="text-zinc-500 text-xs">Real-time mission intervention alerts</CardDescription>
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
              {table.getRowModel().rows?.length ? (
                table.getRowModel().rows.map((row) => (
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
                ))
              ) : (
                <TableRow>
                  <TableCell colSpan={columns.length} className="h-24 text-center text-zinc-500 text-sm">
                    No active alerts.
                  </TableCell>
                </TableRow>
              )}
            </TableBody>
          </Table>
        </div>
      </CardContent>
    </Card>
  );
}
