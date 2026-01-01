import React, { useEffect, useState } from 'react'

export default function App() {
  const [status, setStatus] = useState('loading')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [token, setToken] = useState('')
  const [datasets, setDatasets] = useState([])
  const [dsName, setDsName] = useState('')
  const [dsDesc, setDsDesc] = useState('')

  useEffect(() => {
    fetch('/api/health')
      .then((r) => r.json())
      .then((d) => setStatus(d.status))
      .catch(() => setStatus('offline'))
  }, [])

  async function signup() {
    const r = await fetch('/auth/signup', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email, password }) })
    if (r.ok) alert('Signed up!')
    else alert('Signup failed')
  }

  async function login() {
    const r = await fetch('/auth/login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email, password }) })
    if (r.ok) {
      const d = await r.json()
      setToken(d.access_token)
      alert('Logged in')
    } else alert('Login failed')
  }

  async function fetchDatasets() {
    if (!token) return alert('Login first')
    const r = await fetch('/datasets/', { headers: { Authorization: `Bearer ${token}` } })
    if (r.ok) setDatasets(await r.json())
  }

  async function createDataset() {
    if (!token) return alert('Login first')
    const r = await fetch('/datasets/', { method: 'POST', headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` }, body: JSON.stringify({ name: dsName, description: dsDesc }) })
    if (r.ok) {
      alert('Created')
      setDsName('')
      setDsDesc('')
      fetchDatasets()
    } else alert('Create failed')
  }

  return (
    <div style={{ padding: 24 }}>
      <h1>ADBMS Project</h1>
      <p>Backend status: <strong>{status}</strong></p>

      <h2>Auth</h2>
      <div>
        <input placeholder="email" value={email} onChange={(e) => setEmail(e.target.value)} />
        <input placeholder="password" value={password} onChange={(e) => setPassword(e.target.value)} type="password" />
        <button onClick={signup}>Sign up</button>
        <button onClick={login}>Login</button>
      </div>

      <h3>Token</h3>
      <textarea rows={3} style={{ width: '60%' }} value={token} readOnly />

      <h2>Datasets</h2>
      <div>
        <input placeholder="name" value={dsName} onChange={(e) => setDsName(e.target.value)} />
        <input placeholder="description" value={dsDesc} onChange={(e) => setDsDesc(e.target.value)} />
        <button onClick={createDataset}>Create</button>
        <button onClick={fetchDatasets}>Refresh</button>
      </div>

      <ul>
        {datasets.map((d) => (
          <li key={d.id}>{d.name} — {d.description}</li>
        ))}
      </ul>

      <p>Use the UI to interact with the API locally.</p>
    </div>
  )
}
