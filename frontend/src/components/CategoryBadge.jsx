const STYLES = {
  concert: ['bg-fuchsia-100 text-fuchsia-700', '🎸'],
  conference: ['bg-sky-100 text-sky-700', '🎤'],
  sports: ['bg-emerald-100 text-emerald-700', '🏟️'],
  theatre: ['bg-amber-100 text-amber-800', '🎭'],
  comedy: ['bg-yellow-100 text-yellow-800', '😂'],
  festival: ['bg-rose-100 text-rose-700', '🎪'],
  other: ['bg-stone-100 text-stone-700', '✨'],
}

export const categoryEmoji = (category) => (STYLES[category] || STYLES.other)[1]

export default function CategoryBadge({ category }) {
  const [style, emoji] = STYLES[category] || STYLES.other
  return (
    <span className={`inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-xs font-semibold capitalize ${style}`}>
      <span aria-hidden>{emoji}</span>
      {category}
    </span>
  )
}
