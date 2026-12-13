import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { api, TOKEN_KEY } from '../api/client'

const AuthContext = createContext(null)

function storeToken(token) {
  try {
    if (token) localStorage.setItem(TOKEN_KEY, token)
    else localStorage.removeItem(TOKEN_KEY)
  } catch {
    /* storage unavailable: session lasts until reload */
  }
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  // Restore the session from a saved token on first load.
  useEffect(() => {
    let active = true
    api
      .me()
      .then((u) => active && setUser(u))
      .catch(() => storeToken(null))
      .finally(() => active && setLoading(false))
    return () => {
      active = false
    }
  }, [])

  const logout = useCallback(() => {
    storeToken(null)
    setUser(null)
  }, [])

  // Any 401 from the API (expired token) logs the user out.
  useEffect(() => {
    window.addEventListener('encore:unauthorized', logout)
    return () => window.removeEventListener('encore:unauthorized', logout)
  }, [logout])

  const handleAuth = useCallback((result) => {
    storeToken(result.access_token)
    setUser(result.user)
    return result.user
  }, [])

  const value = useMemo(
    () => ({
      user,
      loading,
      login: (email, password) => api.login({ email, password }).then(handleAuth),
      register: (name, email, password) => api.register({ name, email, password }).then(handleAuth),
      logout,
    }),
    [user, loading, handleAuth, logout],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside <AuthProvider>')
  return ctx
}
