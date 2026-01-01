import { createContext, useContext, useEffect, useState } from 'react'
import { apiFetch } from './api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [token, setToken] = useState(localStorage.getItem('adbms_token') || '')
  const [user, setUser] = useState(null)

  useEffect(() => {
    if (token) {
      localStorage.setItem('adbms_token', token)
      // optionally fetch profile
      apiFetch('/auth/me').then(u => setUser(u)).catch(() => setUser(null))
    } else {
      localStorage.removeItem('adbms_token')
      setUser(null)
    }
  }, [token])

  async function login(email, password) {
    const res = await apiFetch('/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) })
    setToken(res.access_token)
    return res
  }

  async function signup(email, password, full_name) {
    const res = await apiFetch('/auth/signup', { method: 'POST', body: JSON.stringify({ email, password, full_name }) })
    return res
  }

  function logout() {
    setToken('')
  }

  return (
    <AuthContext.Provider value={{ token, user, login, signup, logout }}>{children}</AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
