const API_URL = "http://127.0.0.1:8000"


export async function uploadAudio(
  attemptId: number,
  audioBlob: Blob
) {
  const formData = new FormData()

  formData.append(
    "audio",
    audioBlob,
    `attempt_${attemptId}.webm`
  )

  const response = await fetch(
    `${API_URL}/attempts/${attemptId}/audio`,
    {
      method: "POST",
      body: formData,
    }
  )

  if (!response.ok) {
    throw new Error("Audio upload failed")
  }

  return response.json()
}