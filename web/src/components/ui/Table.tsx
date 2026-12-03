import { ReactNode } from 'react'
import { clsx } from 'clsx'
import { ChevronUp, ChevronDown } from 'lucide-react'
import { useLanguage } from '../../contexts/LanguageContext'

export interface Column<T> {
  key: string
  header: string
  render?: (row: T, index: number) => ReactNode
  className?: string
  sortable?: boolean
  width?: string
}

interface TableProps<T> {
  columns: Column<T>[]
  data: T[]
  keyExtractor: (row: T) => string
  onRowClick?: (row: T) => void
  emptyMessage?: string
  loading?: boolean
  sortBy?: string
  sortOrder?: 'asc' | 'desc'
  onSort?: (key: string) => void
  className?: string
  striped?: boolean
  hoverable?: boolean
}

export function Table<T>({
  columns,
  data,
  keyExtractor,
  onRowClick,
  emptyMessage = 'No data available',
  loading = false,
  sortBy,
  sortOrder,
  onSort,
  className,
  striped = true,
  hoverable = true,
}: TableProps<T>) {
  const { t } = useLanguage()

  const handleSort = (key: string) => {
    if (onSort) onSort(key)
  }

  const getSortIcon = (key: string) => {
    if (sortBy !== key) return null
    return sortOrder === 'asc' ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />
  }

  if (loading) {
    return (
      <div className={clsx('table-container', className)}>
        <table className="table w-full" role="grid">
          <thead>
            <tr>
              {columns.map((col) => (
                <th key={col.key} className={clsx('px-4 py-3 text-right font-medium text-secops-muted bg-secops-dark border-b border-secops-border', col.className)} style={{ width: col.width }}>
                  {col.header}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            <tr>
              <td colSpan={columns.length} className="px-4 py-8 text-center text-secops-muted">
                <div className="flex items-center justify-center gap-2">
                  <svg className="animate-spin h-5 w-5 text-primary-500" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                  </svg>
                  <span>{t('common.loading')}</span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    )
  }

  if (data.length === 0) {
    return (
      <div className={clsx('table-container', className)}>
        <table className="table w-full" role="grid">
          <thead>
            <tr>
              {columns.map((col) => (
                <th key={col.key} className={clsx('px-4 py-3 text-right font-medium text-secops-muted bg-secops-dark border-b border-secops-border', col.className)} style={{ width: col.width }}>
                  {col.header}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            <tr>
              <td colSpan={columns.length} className="px-4 py-12 text-center text-secops-muted">
                {emptyMessage}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    )
  }

  return (
    <div className={clsx('table-container scrollbar-thin', className)}>
      <table className="table w-full" role="grid">
        <thead>
          <tr>
            {columns.map((col) => (
              <th
                key={col.key}
                className={clsx(
                  'px-4 py-3 text-right font-medium text-secops-muted bg-secops-dark border-b border-secops-border',
                  col.sortable && 'cursor-pointer select-none hover:text-secops-text',
                  col.className
                )}
                style={{ width: col.width }}
                onClick={() => col.sortable && handleSort(col.key)}
                aria-sort={sortBy === col.key ? (sortOrder === 'asc' ? 'ascending' : 'descending') : 'none'}
              >
                <div className="flex items-center justify-end gap-1.5">
                  <span>{col.header}</span>
                  {col.sortable && getSortIcon(col.key)}
                </div>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.map((row, rowIndex) => (
            <tr
              key={keyExtractor(row)}
              className={clsx(
                'transition-colors',
                striped && rowIndex % 2 === 1 && 'bg-secops-card/30',
                hoverable && 'hover:bg-secops-card/50',
                onRowClick && 'cursor-pointer'
              )}
              onClick={() => onRowClick?.(row)}
            >
              {columns.map((col) => (
                <td key={col.key} className={clsx('px-4 py-3 border-b border-secops-border/50', col.className)}>
                  {col.render ? col.render(row, rowIndex) : String((row as Record<string, unknown>)[col.key] ?? '')}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}