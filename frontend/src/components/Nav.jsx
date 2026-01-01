import React from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../auth'

export default function Nav() {
  const auth = useAuth()
  return (
    <nav style={{ marginBottom: 16 }}>
      <Link to="/">Home</Link> | <Link to="/dashboard">Dashboard</Link> | <Link to="/login">Login</Link> | <Link to="/signup">Signup</Link>
      {auth.user && <span style={{ marginLeft: 8 }}>Logged as {auth.user.email} <button onClick={() => auth.logout()}>Logout</button></span>}
    </nav>
  )
}
