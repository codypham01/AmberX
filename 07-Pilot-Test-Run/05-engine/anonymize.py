"""AmberX pilot - Bước 1: Ẩn danh hoá CV + Privacy Gate.

Đọc 01-input/cv-original/*.md, sinh:
  - 02-anonymized/<id>.ai_cv.md          (bản duy nhất được phép gửi cho Claude)
  - 02-anonymized/<id>.privacy_report.json (chỉ ghi loại PII + số lượng, KHÔNG ghi giá trị)
  - 01-input/identity_vault.json          (liên kết candidate_id <-> danh tính, tách khỏi luồng AI)

Privacy Gate: sau khi che, quét lại; nếu còn PII thì đánh dấu blocked và không ghi ai_cv.
Chạy: python -I 05-engine/anonymize.py   (từ thư mục 07-Pilot-Test-Run)
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "01-input" / "cv-original"
OUT = ROOT / "02-anonymized"

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?:\+84|0)[\s.]?\d{2,3}(?:[\s.]?\d{3}){2}")
URL = re.compile(r"https?://\S+")
LINE_RULES = [
    # (category, prefix regex, replacement builder)
    ("photo", re.compile(r"^\[Ảnh chân dung\]\s*$"), lambda m, line: "[PHOTO REMOVED]"),
    ("date_of_birth", re.compile(r"^Ngày sinh:"), lambda m, line: "Ngày sinh: [REDACTED]"),
    ("marital_status", re.compile(r"^Tình trạng hôn nhân:"), lambda m, line: "Tình trạng hôn nhân: [REDACTED]"),
    ("religion", re.compile(r"^Tôn giáo:"), lambda m, line: "Tôn giáo: [REDACTED]"),
    ("exact_address", re.compile(r"^Địa chỉ:"), lambda m, line: "Địa điểm: " + ", ".join(p.strip() for p in line.split(":", 1)[1].split(",")[-2:])),
]


def anonymize(cand_id: str, text: str):
    counts = {}
    lines_out = []
    name = None
    for line in text.splitlines():
        m = re.match(r"^Họ tên:\s*(.+)$", line)
        if m:
            name = m.group(1).strip()
            counts["full_name"] = counts.get("full_name", 0) + 1
            lines_out.append(f"Candidate ID: {cand_id}")
            continue
        for cat, rx, repl in LINE_RULES:
            if rx.search(line):
                counts[cat] = counts.get(cat, 0) + 1
                line = repl(None, line)
                break
        lines_out.append(line)
    body = "\n".join(lines_out) + "\n"

    for cat, rx, token in (("email", EMAIL, "[EMAIL REDACTED]"),
                           ("phone", PHONE, "[PHONE REDACTED]"),
                           ("social_url", URL, "[REDACTED]")):
        body, n = rx.subn(token, body)
        if n:
            counts[cat] = counts.get(cat, 0) + n
    if name:
        body, n = re.subn(re.escape(name), cand_id, body)
        if n:
            counts["full_name"] += n
    return body, counts, name


def privacy_gate(body: str, name: str | None):
    remaining = []
    if EMAIL.search(body):
        remaining.append("email")
    if PHONE.search(body):
        remaining.append("phone")
    if URL.search(body):
        remaining.append("social_url")
    if re.search(r"Ngày sinh:\s*(?!\[REDACTED\])\S", body):
        remaining.append("date_of_birth")
    if name and name in body:
        remaining.append("full_name")
    return remaining


def main():
    OUT.mkdir(exist_ok=True)
    vault = {}
    for f in sorted(SRC.glob("CAND-*.md")):
        cand_id = f.stem
        body, counts, name = anonymize(cand_id, f.read_text(encoding="utf-8"))
        remaining = privacy_gate(body, name)
        status = "approved" if not remaining else "blocked"
        report = {
            "candidate_id": cand_id,
            "pii_categories_detected": sorted(counts),
            "pii_removed": sum(counts.values()),
            "pii_remaining": remaining,
            "ai_processing": status,
        }
        (OUT / f"{cand_id}.privacy_report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        if status == "approved":
            (OUT / f"{cand_id}.ai_cv.md").write_text(body, encoding="utf-8")
        vault[cand_id] = {"full_name": name, "original_file": f"01-input/cv-original/{f.name}"}
        # Log chỉ dùng candidate_id, không bao giờ in giá trị PII (spec §61)
        print(f"{cand_id}: removed={report['pii_removed']} categories={report['pii_categories_detected']} gate={status}")
    (ROOT / "01-input" / "identity_vault.json").write_text(
        json.dumps(vault, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
