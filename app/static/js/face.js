(() => {
  const video = document.getElementById("cameraFeed");
  const canvas = document.getElementById("captureCanvas");
  const startButton = document.getElementById("startCamera");
  const captureButton = document.getElementById("captureFrame");
  const submitButton = document.getElementById("submitAttendance");
  const statusBox = document.getElementById("attendanceStatus");
  const challengeText = document.getElementById("challengeText");
  const challengeCount = document.getElementById("challengeCount");

  if (!video || !canvas) return;

  const challenges = [
    "Look straight at the camera and blink once.",
    "Turn your head slightly left, then face the camera.",
    "Turn your head slightly right, then face the camera.",
    "Move a little closer to the camera.",
    "Smile, then relax your face."
  ];
  const frames = [];

  function setStatus(message, ok = true) {
    statusBox.textContent = message;
    statusBox.style.borderColor = ok ? "#d9e0ea" : "#c92a2a";
  }

  function nextChallenge() {
    const challenge = challenges[Math.floor(Math.random() * challenges.length)];
    challengeText.textContent = challenge;
  }

  async function startCamera() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: "user", width: { ideal: 960 }, height: { ideal: 720 } },
        audio: false
      });
      video.srcObject = stream;
      captureButton.disabled = false;
      startButton.disabled = true;
      nextChallenge();
      setStatus("Camera is ready. Complete each challenge and capture three frames.");
    } catch (error) {
      setStatus(`Camera access failed: ${error.message}`, false);
    }
  }

  function captureFrame() {
    const ctx = canvas.getContext("2d");
    const side = Math.min(video.videoWidth, video.videoHeight);
    const sx = (video.videoWidth - side) / 2;
    const sy = (video.videoHeight - side) / 2;
    ctx.drawImage(video, sx, sy, side, side, 0, 0, canvas.width, canvas.height);
    frames.push({
      signature: JSON.stringify(window.SA.signatureFromCanvas(canvas)),
      capturedAt: new Date().toISOString()
    });
    challengeCount.textContent = `${frames.length}/3 frames captured`;
    if (frames.length >= 3) {
      submitButton.disabled = false;
      captureButton.disabled = true;
      challengeText.textContent = "Ready to mark attendance.";
      setStatus("Liveness capture complete. Submit to recognize and mark attendance.");
    } else {
      nextChallenge();
      setStatus(`Frame ${frames.length} captured. Complete the next challenge.`);
    }
  }

  async function submitAttendance() {
    submitButton.disabled = true;
    setStatus("Matching face and validating liveness...");
    try {
      const response = await fetch("/attendance/api/mark", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ frames })
      });
      const result = await response.json();
      if (!response.ok || !result.ok) {
        throw new Error(result.message || "Attendance could not be marked.");
      }
      setStatus(`${result.message} Confidence: ${result.confidence}%. Liveness: ${result.liveness}%.`);
    } catch (error) {
      submitButton.disabled = false;
      setStatus(error.message, false);
    }
  }

  startButton.addEventListener("click", startCamera);
  captureButton.addEventListener("click", captureFrame);
  submitButton.addEventListener("click", submitAttendance);
})();
