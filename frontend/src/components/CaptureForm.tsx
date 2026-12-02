import { useState, type FormEvent } from "react"

import { createNote } from "@/api/notes"
import { Button } from "@/components/ui/button"
import { Textarea } from "@/components/ui/textarea"

type Status = "idle" | "saving" | "saved" | "error"

export function CaptureForm() {
  const [content, setContent] = useState("")
  const [status, setStatus] = useState<Status>("idle")

  const canSave = content.trim() !== "" && status !== "saving"

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!canSave) return

    setStatus("saving")
    try {
      await createNote({ content })
      setContent("")
      setStatus("saved")
    } catch {
      setStatus("error")
    }
  }

  function handleChange(value: string) {
    setContent(value)
    if (status === "saved" || status === "error") setStatus("idle")
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-3">
      <Textarea
        autoFocus
        aria-label="Note"
        placeholder="Type or paste what you learned…"
        value={content}
        onChange={(event) => handleChange(event.target.value)}
        className="min-h-40"
      />
      <div className="flex items-center justify-between gap-3">
        <p role="status" className="text-sm">
          {status === "saved" && (
            <span className="text-muted-foreground">Saved.</span>
          )}
          {status === "error" && (
            <span className="text-destructive">
              Couldn't save the note. Is the API running?
            </span>
          )}
        </p>
        <Button type="submit" disabled={!canSave}>
          {status === "saving" ? "Saving…" : "Save"}
        </Button>
      </div>
    </form>
  )
}
