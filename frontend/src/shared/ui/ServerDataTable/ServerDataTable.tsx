import { flexRender, getCoreRowModel, useReactTable, type ColumnDef } from '@tanstack/react-table';
import { Pagination, Spin } from 'antd';

import './ServerDataTable.css';

interface ServerDataTableProps<T> {
  columns: ColumnDef<T, unknown>[];
  data: T[];
  page: number;
  pageSize: number;
  total: number;
  isLoading: boolean;
  onPageChange: (page: number) => void;
  emptyText?: string;
}

export function ServerDataTable<T>({
  columns,
  data,
  page,
  pageSize,
  total,
  isLoading,
  onPageChange,
  emptyText = 'Нет данных',
}: ServerDataTableProps<T>) {
  const pageCount = Math.max(1, Math.ceil(total / pageSize) || 1);
  // eslint-disable-next-line react-hooks/incompatible-library -- TanStack Table useReactTable
  const table = useReactTable({
    data,
    columns,
    getCoreRowModel: getCoreRowModel(),
    manualPagination: true,
    pageCount,
    state: {
      pagination: {
        pageIndex: page - 1,
        pageSize,
      },
    },
  });

  return (
    <div className="server-data-table-container">
      <Spin spinning={isLoading} className="server-data-table-spin">
        <div
          className={`server-data-table-scroll${isLoading ? ' server-data-table-scroll--loading' : ''}`}
        >
          <table className="server-data-table-grid">
            <thead>
              {table.getHeaderGroups().map(hg => (
                <tr key={hg.id}>
                  {hg.headers.map(h => (
                    <th key={h.id} className="server-data-table-th">
                      {flexRender(h.column.columnDef.header, h.getContext())}
                    </th>
                  ))}
                </tr>
              ))}
            </thead>
            <tbody>
              {table.getRowModel().rows.length === 0 && !isLoading ? (
                <tr>
                  <td colSpan={columns.length} className="server-data-table-empty">
                    {emptyText}
                  </td>
                </tr>
              ) : (
                table.getRowModel().rows.map(row => (
                  <tr key={row.id}>
                    {row.getVisibleCells().map(cell => (
                      <td key={cell.id} className="server-data-table-td">
                        {flexRender(cell.column.columnDef.cell, cell.getContext())}
                      </td>
                    ))}
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
        <div className="server-data-table-pagination">
          <Pagination
            current={page}
            pageSize={pageSize}
            total={total}
            showSizeChanger={false}
            onChange={p => onPageChange(p)}
            showTotal={(t, range) => `${range[0]}-${range[1]} из ${t}`}
          />
        </div>
      </Spin>
    </div>
  );
}
