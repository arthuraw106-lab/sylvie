import { clsx } from 'clsx'

interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: 'default' | 'primary' | 'success' | 'warning' | 'danger' | 'info' | 'outline'
  size?: 'sm' | 'md'
  dot?: boolean
}

export const Badge = ({ className, variant = 'default', size = 'md', dot, children, ...props }: BadgeProps) => {
  const variants = {
    default: 'bg-secops-border text-secops-muted',
    primary: 'bg-primary-500/20 text-primary-400',
    success: 'bg-green-500/20 text-green-400',
    warning: 'bg-yellow-500/20 text-yellow-400',
    danger: 'bg-red-500/20 text-red-400',
    info: 'bg-blue-500/20 text-blue-400',
    outline: 'border border-secops-border text-secops-text bg-transparent',
  }

  const sizes = {
    sm: 'px-2 py-0.5 text-xs',
    md: 'px-2.5 py-0.5 text-xs',
  }

  return (
    <span
      className={clsx(
        'inline-flex items-center gap-1.5 rounded-full font-medium',
        variants[variant],
        sizes[size],
        className
      )}
      {...props}
    >
      {dot && <span className={clsx('h-1.5 w-1.5 rounded-full', {
        'bg-primary-400': variant === 'primary',
        'bg-green-400': variant === 'success',
        'bg-yellow-400': variant === 'warning',
        'bg-red-400': variant === 'danger',
        'bg-blue-400': variant === 'info',
        'bg-secops-muted': variant === 'default',
        'bg-secops-text': variant === 'outline',
      })} />}
      {children}
    </span>
  )
}

export const StatusBadge = ({ status }: { status: string }) => {
  const statusConfig: Record<string, { label: string; variant: BadgeProps['variant']; dot: boolean }> = {
    planning: { label: 'Planning', variant: 'info', dot: true },
    active: { label: 'Active', variant: 'success', dot: true },
    paused: { label: 'Paused', variant: 'warning', dot: true },
    completed: { label: 'Completed', variant: 'primary', dot: true },
    cancelled: { label: 'Cancelled', variant: 'default', dot: false },
    failed: { label: 'Failed', variant: 'danger', dot: true },
    available: { label: 'Available', variant: 'success', dot: true },
    allocated: { label: 'Allocated', variant: 'warning', dot: true },
    maintenance: { label: 'Maintenance', variant: 'info', dot: true },
    provisioning: { label: 'Provisioning', variant: 'info', dot: true },
    running: { label: 'Running', variant: 'success', dot: true },
    stopped: { label: 'Stopped', variant: 'default', dot: true },
  }

  const config = statusConfig[status] || { label: status, variant: 'default', dot: false }
  
  return <Badge variant={config.variant} dot={config.dot}>{config.label}</Badge>
}