window.SA = (() => {
  function drawTrendChart() {
    const canvas = document.getElementById("trendChart");
    if (!canvas) return;

    const labels = JSON.parse(canvas.dataset.labels || "[]");
    const values = JSON.parse(canvas.dataset.values || "[]");
    const rect = canvas.getBoundingClientRect();
    const ratio = window.devicePixelRatio || 1;
    canvas.width = rect.width * ratio;
    canvas.height = rect.height * ratio;
    const ctx = canvas.getContext("2d");
    ctx.scale(ratio, ratio);

    const width = rect.width;
    const height = rect.height;
    const pad = 36;
    const max = Math.max(...values, 1);
    ctx.clearRect(0, 0, width, height);
    ctx.strokeStyle = "#d9e0ea";
    ctx.lineWidth = 1;
    for (let i = 0; i < 5; i += 1) {
      const y = pad + ((height - pad * 2) / 4) * i;
      ctx.beginPath();
      ctx.moveTo(pad, y);
      ctx.lineTo(width - pad, y);
      ctx.stroke();
    }

    ctx.strokeStyle = "#146c94";
    ctx.fillStyle = "rgba(20, 108, 148, 0.14)";
    ctx.lineWidth = 3;
    ctx.beginPath();
    values.forEach((value, index) => {
      const x = pad + ((width - pad * 2) / Math.max(values.length - 1, 1)) * index;
      const y = height - pad - (value / max) * (height - pad * 2);
      if (index === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.stroke();
    ctx.lineTo(width - pad, height - pad);
    ctx.lineTo(pad, height - pad);
    ctx.closePath();
    ctx.fill();

    ctx.fillStyle = "#667085";
    ctx.font = "12px Segoe UI, Arial";
    labels.forEach((label, index) => {
      if (index % 2 !== 0 && labels.length > 8) return;
      const x = pad + ((width - pad * 2) / Math.max(labels.length - 1, 1)) * index;
      ctx.fillText(label, x - 16, height - 10);
    });
  }

  function signatureFromCanvas(canvas, size = 16) {
    const work = document.createElement("canvas");
    work.width = size;
    work.height = size;
    const wctx = work.getContext("2d");
    wctx.drawImage(canvas, 0, 0, size, size);
    const { data } = wctx.getImageData(0, 0, size, size);
    const values = [];
    for (let i = 0; i < data.length; i += 4) {
      values.push((data[i] * 0.299 + data[i + 1] * 0.587 + data[i + 2] * 0.114) / 255);
    }
    const mean = values.reduce((sum, value) => sum + value, 0) / values.length;
    return values.map((value) => Number((value - mean).toFixed(4)));
  }

  function initRegistrationSignature() {
    const form = document.querySelector("[data-face-registration]");
    if (!form) return;
    const input = form.querySelector('input[type="file"][name="photo"]');
    const hidden = form.querySelector('input[name="face_signature"]');
    const preview = form.querySelector("[data-photo-preview]");
    if (!input || !hidden || !preview) return;

    input.addEventListener("change", () => {
      const file = input.files && input.files[0];
      if (!file) return;
      const img = new Image();
      img.onload = () => {
        const ctx = preview.getContext("2d");
        ctx.clearRect(0, 0, preview.width, preview.height);
        const side = Math.min(img.width, img.height);
        const sx = (img.width - side) / 2;
        const sy = (img.height - side) / 2;
        ctx.drawImage(img, sx, sy, side, side, 0, 0, preview.width, preview.height);
        hidden.value = JSON.stringify(signatureFromCanvas(preview));
      };
      img.src = URL.createObjectURL(file);
    });
  }

  document.addEventListener("DOMContentLoaded", initRegistrationSignature);
  window.addEventListener("resize", drawTrendChart);

  return { drawTrendChart, signatureFromCanvas };
})();
