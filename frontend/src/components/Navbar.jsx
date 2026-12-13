import { Link, NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

const linkClass = ({ isActive }) =>
  `whitespace-nowrap rounded-lg px-2.5 py-2 text-sm sm:px-3 font-medium transition ${
    isActive ? 'bg-white/10 text-white' : 'text-stone-300 hover:text-white'
  }`

export default function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  return (
    <header className="sticky top-0 z-40 border-b border-white/10 bg-ink/95 backdrop-blur">
      <nav className="mx-auto flex max-w-6xl items-center justify-between gap-3 px-4 py-3 sm:px-6">
        <Link to="/" className="flex items-center gap-2">
          <img src="/ticket.svg" alt="" className="h-8 w-8" />
          <span className="hidden font-display text-lg font-bold tracking-tight text-white min-[400px]:inline">encore</span>
        </Link>

        {user && (
          <div className="flex items-center gap-1 sm:gap-2">
            <NavLink to="/" end className={linkClass}>Events</NavLink>
            <NavLink to="/bookings" className={linkClass}><span className="hidden sm:inline">My </span>Bookings</NavLink>
            <div className="ml-2 hidden items-center gap-2 border-l border-white/10 pl-4 sm:flex">
              <span className="text-sm text-stone-300">{user.name}</span>
              {user.is_admin && (
                <span className="rounded-full bg-brand-500/20 px-2 py-0.5 text-xs font-semibold text-brand-400">Admin</span>
              )}
            </div>
            <button
              onClick={() => {
                logout()
                navigate('/login')
              }}
              className="ml-1 whitespace-nowrap rounded-lg px-2.5 py-2 text-sm sm:px-3 font-medium text-stone-400 transition hover:text-white"
            >
              Log out
            </button>
          </div>
        )}
      </nav>
    </header>
  )
}
