import { useRecorder } from "../hooks/useRecorder"
import { uploadAudio } from "../services/api"


export default function Practice() {
  const {
    isRecording,
    seconds,
    audioBlob,
    startRecording,
    stopRecording,
    resetRecording,
  } = useRecorder()


  const attemptId = 1


  const handleUpload = async () => {
    if (!audioBlob) {
      return
    }

    try {
      const result = await uploadAudio(
        attemptId,
        audioBlob
      )

      console.log(result)

      alert("Recording uploaded successfully!")
    } catch (error) {
      console.error(error)
      alert("Upload failed.")
    }
  }


  return (
    <div
      style={{
        maxWidth: "600px",
        margin: "0 auto",
        padding: "40px 20px",
        textAlign: "center",
      }}
    >
      <h1>Speaking Practice</h1>

      <p>
        Describe a technology you use frequently
        and explain why you find it useful.
      </p>


      <div
        style={{
          fontSize: "48px",
          margin: "30px 0",
        }}
      >
        {String(Math.floor(seconds / 60)).padStart(2, "0")}:
        {String(seconds % 60).padStart(2, "0")}
      </div>


      {!isRecording && !audioBlob && (
        <button onClick={startRecording}>
          Start Recording
        </button>
      )}


      {isRecording && (
        <button onClick={stopRecording}>
          Stop Recording
        </button>
      )}


      {audioBlob && (
        <div style={{ marginTop: "30px" }}>
          <p>Recording complete.</p>

          <audio
            controls
            src={URL.createObjectURL(audioBlob)}
          />

          <br />
          <br />

          <button onClick={handleUpload}>
            Upload Recording
          </button>

          <br />
          <br />

          <button onClick={resetRecording}>
            Record Again
          </button>
        </div>
      )}
    </div>
  )
}