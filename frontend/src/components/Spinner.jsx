export default function Spinner({ className = '' }) {
  return (
    <div className={`flex justify-center ${className}`} role="status" aria-label="Loading">
      <div className="h-8 w-8 animate-spin rounded-full border-4 border-stone-200 border-t-brand-500" />
    </div>
  )
}
