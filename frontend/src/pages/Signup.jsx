import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../auth'

export default function Signup() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [fullName, setFullName] = useState('')
  const auth = useAuth()
  const nav = useNavigate()

  async function onSubmit(e) {
    e.preventDefault()
    try {
      await auth.signup(email, password, fullName)
      alert('Signup successful — you may now login')
      nav('/login')
    } catch (err) {
      alert('Signup failed: ' + err.message)
    }
  }

  return (
    <div>
      <h2>Sign up</h2>
      <form onSubmit={onSubmit}>
        <div>
          <input placeholder="full name" value={fullName} onChange={(e) => setFullName(e.target.value)} />
        </div>
        <div>
          <input placeholder="email" value={email} onChange={(e) => setEmail(e.target.value)} />
        </div>
        <div>
          <input placeholder="password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
        </div>
        <button type="submit">Sign up</button>
      </form>
    </div>
  )
}
