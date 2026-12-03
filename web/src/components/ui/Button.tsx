import { forwardRef, ButtonHTMLAttributes, ElementType } from 'react'
import { clsx } from 'clsx'
import { Slot } from '@radix-ui/react-slot'

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'danger' | 'ghost' | 'outline'
  size?: 'sm' | 'md' | 'lg'
  loading?: boolean
  asChild?: boolean
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = 'primary', size = 'md', loading, disabled, children, asChild = false, ...props }, ref) => {
    const baseClasses = 'inline-flex items-center justify-center gap-2 font-medium rounded-lg transition-all duration-200 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-secops-dark disabled:opacity-50 disabled:cursor-not-allowed'
    
    const variants = {
      primary: 'bg-primary-600 text-white hover:bg-primary-500 focus:ring-primary-500',
      secondary: 'bg-secops-card text-secops-text border border-secops-border hover:bg-secops-border focus:ring-secops-border',
      danger: 'bg-red-600 text-white hover:bg-red-500 focus:ring-red-500',
      ghost: 'bg-transparent hover:bg-secops-card focus:ring-secops-border',
      outline: 'bg-transparent border border-secops-border text-secops-text hover:bg-secops-card focus:ring-secops-border',
    }
    
    const sizes = {
      sm: 'px-3 py-1.5 text-sm',
      md: 'px-4 py-2.5 text-base',
      lg: 'px-6 py-3 text-lg',
    }

    const Comp: ElementType = asChild ? Slot : 'button'
    
    // When asChild is true, Slot expects exactly one child.
    // Don't render loading spinner inside Slot - let the child component handle loading.
    const slotChildren = asChild ? children : (
      <>
        {loading && (
          <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
          </svg>
        )}
        {children}
      </>
    )

    return (
      <Comp
        ref={ref}
        className={clsx(baseClasses, variants[variant], sizes[size], className)}
        disabled={disabled || loading}
        {...props}
      >
        {slotChildren}
      </Comp>
    )
  }
)

Button.displayName = 'Button'