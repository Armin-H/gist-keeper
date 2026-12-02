// Mirrors the API's NoteCreate / TagRead / NoteRead models.
export type NoteCreate = {
  content: string
  tags?: string[]
}

export type Tag = {
  name: string
}

export type Note = {
  id: string
  content: string
  tags: Tag[]
}

export async function createNote(note: NoteCreate): Promise<Note> {
  const response = await fetch("/notes", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(note),
  })
  if (!response.ok) {
    throw new Error(`Saving the note failed (HTTP ${response.status})`)
  }
  return response.json()
}
