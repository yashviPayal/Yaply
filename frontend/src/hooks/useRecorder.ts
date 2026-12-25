import { useRef, useState } from "react"

export function useRecorder() {
  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const chunksRef = useRef<Blob[]>([])
  const timerRef = useRef<number | null>(null)

  const [isRecording, setIsRecording] = useState(false)
  const [seconds, setSeconds] = useState(0)
  const [audioBlob, setAudioBlob] = useState<Blob | null>(null)

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: true,
      })

      chunksRef.current = []
      setAudioBlob(null)
      setSeconds(0)

      const recorder = new MediaRecorder(stream)

      mediaRecorderRef.current = recorder

      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data)
        }
      }

      recorder.onstop = () => {
        const blob = new Blob(chunksRef.current, {
          type: "audio/webm",
        })

        setAudioBlob(blob)

        stream.getTracks().forEach((track) => {
          track.stop()
        })
      }

      recorder.start()

      setIsRecording(true)

      timerRef.current = window.setInterval(() => {
        setSeconds((previous) => {
          if (previous >= 59) {
            stopRecording()
            return 60
          }

          return previous + 1
        })
      }, 1000)
    } catch (error) {
      console.error("Microphone access failed:", error)
      alert("Could not access your microphone.")
    }
  }

  const stopRecording = () => {
    const recorder = mediaRecorderRef.current

    if (recorder && recorder.state !== "inactive") {
      recorder.stop()
    }

    setIsRecording(false)

    if (timerRef.current !== null) {
      window.clearInterval(timerRef.current)
      timerRef.current = null
    }
  }

  const resetRecording = () => {
    setAudioBlob(null)
    setSeconds(0)
  }

  return {
    isRecording,
    seconds,
    audioBlob,
    startRecording,
    stopRecording,
    resetRecording,
  }
}