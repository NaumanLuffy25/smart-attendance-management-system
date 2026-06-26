import csv
import io


def attendance_csv(records):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Name", "ID", "Department", "Date", "Time", "Status", "Confidence", "Liveness"])
    for record in records:
        writer.writerow([
            record.user.name,
            record.user.identifier,
            record.user.department,
            record.date.isoformat(),
            record.marked_at.strftime("%H:%M:%S"),
            record.status,
            f"{record.confidence * 100:.1f}%",
            f"{record.liveness_score * 100:.1f}%",
        ])
    return output.getvalue()


def attendance_pdf(records):
    lines = ["Smart Attendance Report", ""]
    for record in records[:120]:
        lines.append(
            f"{record.date.isoformat()} {record.marked_at.strftime('%H:%M')}  "
            f"{record.user.identifier}  {record.user.name}  {record.user.department}  {record.status}"
        )
    if len(records) > 120:
        lines.append(f"... {len(records) - 120} additional records omitted from PDF preview.")
    return _simple_pdf(lines)


def _simple_pdf(lines):
    escaped = [_escape_pdf(line) for line in lines]
    stream_lines = ["BT", "/F1 11 Tf", "50 790 Td", "14 TL"]
    for index, line in enumerate(escaped):
        if index:
            stream_lines.append("T*")
        stream_lines.append(f"({line}) Tj")
    stream_lines.append("ET")
    stream = "\n".join(stream_lines).encode("latin-1", errors="replace")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
    ]
    output = io.BytesIO()
    output.write(b"%PDF-1.4\n")
    offsets = [0]
    for number, obj in enumerate(objects, start=1):
        offsets.append(output.tell())
        output.write(f"{number} 0 obj\n".encode())
        output.write(obj)
        output.write(b"\nendobj\n")
    xref = output.tell()
    output.write(f"xref\n0 {len(objects) + 1}\n".encode())
    output.write(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        output.write(f"{offset:010d} 00000 n \n".encode())
    output.write(f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode())
    return output.getvalue()


def _escape_pdf(value):
    return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
