import React, { useEffect, useState } from 'react'
import { apiFetch } from '../api'
import DatasetForm from '../components/DatasetForm'

export default function Dashboard() {
  const [datasets, setDatasets] = useState([])
  const [editing, setEditing] = useState(null)

  async function load() {
    try {
      const res = await apiFetch('/datasets/')
      setDatasets(res)
    } catch (err) {
      alert('Failed to load datasets: ' + err.message)
    }
  }

  useEffect(() => { load() }, [])

  return (
    <div>
      <h2>My Datasets</h2>
      <DatasetForm onSaved={load} editing={editing} setEditing={setEditing} />
      <ul>
        {datasets.map(ds => (
          <li key={ds.id}>
            <strong>{ds.name}</strong> — {ds.description}
            <button onClick={() => setEditing(ds)}>Edit</button>
            <button onClick={async () => { try { await apiFetch(`/datasets/${ds.id}`, { method: 'DELETE' }); load() } catch (e) { alert('Delete failed') } }}>Delete</button>
          </li>
        ))}
      </ul>
    </div>
  )
}
