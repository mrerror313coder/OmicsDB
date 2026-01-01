import React, { useEffect, useState } from 'react'
import { apiFetch } from '../api'

export default function DatasetForm({ editing, setEditing, onSaved }) {
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')

  useEffect(() => {
    if (editing) {
      setName(editing.name)
      setDescription(editing.description)
    } else {
      setName('')
      setDescription('')
    }
  }, [editing])

  async function submit(e) {
    e.preventDefault()
    try {
      if (editing) {
        await apiFetch(`/datasets/${editing.id}`, { method: 'PUT', body: JSON.stringify({ name, description }) })
      } else {
        await apiFetch('/datasets/', { method: 'POST', body: JSON.stringify({ name, description }) })
      }
      setEditing(null)
      setName('')
      setDescription('')
      if (onSaved) onSaved()
    } catch (err) {
      alert('Save failed: ' + err.message)
    }
  }

  return (
    <form onSubmit={submit} style={{ marginBottom: 12 }}>
      <input placeholder="Name" value={name} onChange={(e) => setName(e.target.value)} />
      <input placeholder="Description" value={description} onChange={(e) => setDescription(e.target.value)} />
      <button type="submit">{editing ? 'Update' : 'Create'}</button>
      {editing && <button type="button" onClick={() => setEditing(null)}>Cancel</button>}
    </form>
  )
}
