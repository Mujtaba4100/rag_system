import clsx from 'clsx'

export default function LoadingSpinner({ size = 'md', className }) {
  const sizeClasses = {
    sm: 'w-4 h-4',
    md: 'w-8 h-8',
    lg: 'w-12 h-12',
  }
  
  return (
    <div className={clsx("flex items-center justify-center", className)}>
      <div 
        className={clsx(
          "animate-spin rounded-full border-2 border-slate-200 border-t-primary-600",
          sizeClasses[size]
        )}
      />
    </div>
  )
}

export function LoadingDots({ className }) {
  return (
    <div className={clsx("loading-dots text-slate-400", className)}>
      <span></span>
      <span></span>
      <span></span>
    </div>
  )
}

export function PageLoader() {
  return (
    <div className="flex items-center justify-center min-h-[400px]">
      <LoadingSpinner size="lg" />
    </div>
  )
}
