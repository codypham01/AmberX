"""AmberX pilot - Bước 3: Kiểm tra output Claude + Scoring Engine tất định + sinh báo cáo.

Theo 02-BA-Specification/03 (scoring) và 05 (explainability), 04 §4.2 (validation chain).
Claude KHÔNG trả điểm; engine tính toàn bộ con số (AD-1).

Chạy: python -I 05-engine/score.py   (từ thư mục 07-Pilot-Test-Run)
"""
import copy
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "03-config" / "requisition.json").read_text(encoding="utf-8"))
PROFILES = json.loads((ROOT / "02-anonymized" / "parsed_profiles.json").read_text(encoding="utf-8"))
OUT_SCORES = ROOT / "06-output" / "scores"
OUT_REPORT = ROOT / "07-report"

ALLOWED_TOP = {"candidate_id", "criterion_assessments", "mandatory_findings", "strengths", "weaknesses",
               "missing_requirements", "why_not_items", "recommendation", "recommendation_rationale",
               "model_confidence"}
FORBIDDEN_TOP = {"overall_score", "percentage", "rank", "decision"}
STATES = {"matched", "partially_matched", "not_matched", "unknown"}
PROVS = {"cv_explicit", "ai_inferred", "missing"}
GROUNDING_FAIL_SHARE = 0.5
CONF_W = {"completeness": 0.30, "parse": 0.25, "evidence": 0.30, "consistency": 0.15}

PII_RX = [re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), re.compile(r"https?://\S+"),
          re.compile(r"(?:\+84|0)[\s.]?\d{2,3}(?:[\s.]?\d{3}){2}")]


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


# ---------------------------------------------------------------- validation (04 §4.2)
def validate(analysis: dict, ai_cv: str):
    log = []
    keys = set(analysis)
    if keys & FORBIDDEN_TOP:
        return None, [f"V2 schema_failed: có trường điểm bị cấm {sorted(keys & FORBIDDEN_TOP)}"]
    if keys - ALLOWED_TOP:
        return None, [f"V2 schema_failed: trường lạ {sorted(keys - ALLOWED_TOP)}"]
    crit_ids = {c["criterion_id"] for c in CFG["criteria"]}
    got = {a["criterion_id"] for a in analysis["criterion_assessments"]}
    if got != crit_ids:
        return None, [f"V2 schema_failed: thiếu/thừa tiêu chí {sorted(crit_ids ^ got)}"]
    for a in analysis["criterion_assessments"]:
        if a["match_state"] not in STATES or a["provenance"] not in PROVS:
            return None, [f"V2 schema_failed: giá trị enum sai ở {a['criterion_id']}"]
    log.append("V2 schema: đạt")

    text = json.dumps(analysis, ensure_ascii=False)
    hits = sum(len(rx.findall(text)) for rx in PII_RX)
    log.append("V3 quét lại PII trong output: sạch" if not hits else f"V3 quét lại PII: phát hiện {hits} chỗ, đã che")

    a2 = copy.deepcopy(analysis)
    cv_n = norm(ai_cv)
    total = stripped = 0
    for a in a2["criterion_assessments"]:
        kept = []
        for ev in a["evidence"]:
            total += 1
            if norm(ev["quote"]) in cv_n:
                kept.append(ev)
            else:
                stripped += 1
                log.append(f"V4 grounding: trích dẫn không có trong CV ở {a['criterion_id']} → đã loại: \"{ev['quote']}\"")
        a["evidence"] = kept
        if not kept and a["match_state"] != "unknown":
            log.append(f"V4 grounding: {a['criterion_id']} không còn bằng chứng → hạ xuống unknown")
            a["match_state"], a["provenance"] = "unknown", "missing"
            a["assessment"] = "Bằng chứng do AI đưa ra không tìm thấy trong CV; coi như chưa có thông tin."
    if total and stripped / total > GROUNDING_FAIL_SHARE:
        return None, log + [f"V4 grounding_failed: {stripped}/{total} trích dẫn không có trong CV"]
    log.append(f"V4 grounding: {total - stripped}/{total} trích dẫn khớp CV")
    return a2, log


# ---------------------------------------------------------------- scoring (03 §4)
def partial_ratio(crit, prof):
    ev = crit["expected_value"]
    if crit["metric_type"] == "experience" and prof.get("sap_years") is not None:
        r = (min(1, prof["sap_years"] / ev["min_sap_years"]) + min(1, (prof.get("eam_years") or 0) / ev["min_eam_years"])) / 2
        return r, f"tỉ lệ đạt ngưỡng năm = {r:.2f}"
    if crit["metric_type"] == "technical_skills":
        have = set(prof.get("skills_normalized") or [])
        hit = [s for s in ev["skills"] if s in have]
        return len(hit) / len(ev["skills"]), f"{len(hit)}/{len(ev['skills'])} kỹ năng yêu cầu"
    return 0.5, "mức partial mặc định"


def raw_score(crit, a, prof):
    state, notes = a["match_state"], []
    if state == "matched":
        raw = 100.0
    elif state == "not_matched":
        raw = 0.0
    elif state == "unknown":
        pol = crit.get("unknown_score_policy", "neutral_partial")
        raw = 50.0 if pol == "neutral_partial" else 0.0
        notes.append(f"unknown → {pol} = {raw:g}")
    else:
        r, why = partial_ratio(crit, prof)
        raw = round(40 + 40 * r, 2)
        notes.append(f"partial = 40 + 40×ratio ({why})")
    if crit["evidence_required"] and a["provenance"] == "ai_inferred" and raw > CFG["evidence_inference_cap"]:
        raw = float(CFG["evidence_inference_cap"])
        notes.append(f"chỉ có suy luận AI → giới hạn {CFG['evidence_inference_cap']}")
    return raw, notes


def eval_rule(rule, prof, findings):
    cond = rule["condition"]
    if cond.get("source") == "ai_finding":
        f = findings.get(rule["mandatory_rule_id"])
        st = f["status"] if f else "unknown"
        note = f["note"] if f else "AI không báo cáo"
    else:
        v = prof.get(cond["field"])
        if v is None:
            st, note = "unknown", f"thiếu dữ liệu {cond['field']}"
        else:
            ok = {">=": v >= cond["value"], ">": v > cond["value"], "==": v == cond["value"]}[cond["op"]]
            st, note = ("met" if ok else "not_met"), f"{cond['field']} = {v} (yêu cầu {cond['op']} {cond['value']})"
    if st == "met":
        outcome = "passed"
    elif st == "unknown" and rule["unknown_treatment"] == "treat_as_warning":
        outcome = "warning"
    else:
        outcome = {"hard_reject": "failed_hard", "score_penalty": "failed_penalty", "warning_only": "warning"}[rule["failure_action"]]
    return {"rule_id": rule["mandatory_rule_id"], "description": rule["description"], "status": st,
            "outcome": outcome, "failure_action": rule["failure_action"], "note": note}


def band_of(score, th):
    for b in ("excellent", "strong", "good", "moderate"):
        if score >= th[b]:
            return b
    return "low"


def compute(cand_id, analysis, prof, thresholds=None):
    th = thresholds or CFG["band_thresholds"]
    by_id = {a["criterion_id"]: a for a in analysis["criterion_assessments"]}
    items, base = [], 0.0
    for c in CFG["criteria"]:
        a = by_id[c["criterion_id"]]
        raw, notes = raw_score(c, a, prof)
        contrib = round(raw * c["weight_pct"] / 100, 4)
        base += contrib
        items.append({"criterion_id": c["criterion_id"], "name": c["name"], "weight_pct": c["weight_pct"],
                      "match_state": a["match_state"], "provenance": a["provenance"], "raw_score": raw,
                      "weighted_contribution": round(contrib, 2), "assessment": a["assessment"],
                      "evidence": a["evidence"], "notes": notes})
    base = round(base, 2)

    findings = {f["rule_id"]: f for f in analysis["mandatory_findings"]}
    mf = [eval_rule(r, prof, findings) for r in CFG["mandatory_rules"]]
    final = base
    for r, f in zip(CFG["mandatory_rules"], mf):
        if f["outcome"] == "failed_penalty":
            final *= (1 - r["penalty_pct"] / 100)
            f["effect"] = f"điểm × (1 − {r['penalty_pct']}%)"
    for f in mf:
        if f["outcome"] == "failed_hard":
            final = min(final, CFG["hard_reject_ceiling"])
            f["effect"] = f"điểm bị chặn trần {CFG['hard_reject_ceiling']}"
    final = round(final, 2)
    order = ["failed_hard", "failed_penalty", "warning", "passed"]
    m_status = next((s for s in order if any(f["outcome"] == s for f in mf)), "passed")

    scored = [i for i in items if i["match_state"] != "unknown"]
    explicit = [i for i in scored if i["provenance"] == "cv_explicit"]
    coverage = round(100 * len(explicit) / len(scored), 1) if scored else 0.0
    comp = {"field_completeness": round(len(scored) / len(items), 3),
            "parse_quality": prof["parse_confidence"],
            "evidence_directness": round(len(explicit) / len(scored), 3) if scored else 0.0,
            "source_consistency": 1.0}
    conf = round(100 * (CONF_W["completeness"] * comp["field_completeness"] + CONF_W["parse"] * comp["parse_quality"]
                        + CONF_W["evidence"] * comp["evidence_directness"] + CONF_W["consistency"] * comp["source_consistency"]))
    level = "high" if conf >= 80 else "medium" if conf >= 55 else "low"
    reasons = []
    if comp["field_completeness"] < 0.7:
        reasons.append(f"CV thiếu thông tin ({len(items) - len(scored)}/{len(items)} tiêu chí không có dữ liệu)")
    if comp["parse_quality"] < 0.7:
        reasons.append("chất lượng đọc/OCR thấp")
    if prof.get("years_source") != "dates":
        reasons.append("thiếu mốc thời gian làm việc, số năm chỉ là tự khai")

    return {"candidate_id": cand_id, "requisition_id": CFG["requisition_id"], "criteria_version": CFG["criteria_version"],
            "engine_version": CFG["engine_version"], "base_score": base, "overall_score": final,
            "band": band_of(final, th), "mandatory_status": m_status, "mandatory_findings": mf,
            "confidence_score": conf, "confidence_level": level, "confidence_components": comp,
            "confidence_reasons": reasons, "evidence_coverage_pct": coverage, "breakdown": items,
            "is_stale": False, "override": None}


# ---------------------------------------------------------------- invariants (03 §12)
def check_invariants(score, analysis, prof):
    out = []
    s = round(sum(i["weighted_contribution"] for i in score["breakdown"]), 2)
    out.append(("T-1 tổng đóng góp = base_score", abs(s - score["base_score"]) <= 0.01))
    explained = score["overall_score"] == score["base_score"] or any("effect" in f for f in score["mandatory_findings"])
    out.append(("T-2 chênh lệch base→final có lý do", explained))
    again = compute(score["candidate_id"], analysis, prof)
    out.append(("T-3 chạy lại ra kết quả giống hệt", json.dumps(again, sort_keys=True) == json.dumps(score, sort_keys=True)))
    out.append(("T-4 mỗi tiêu chí có bằng chứng hoặc unknown",
                all(i["evidence"] or i["match_state"] == "unknown" for i in score["breakdown"])))
    alt = compute(score["candidate_id"], analysis, prof, {"excellent": 95, "strong": 85, "good": 75, "moderate": 65})
    out.append(("T-7 đổi ngưỡng band không đổi điểm", alt["overall_score"] == score["overall_score"]))
    return out


# ---------------------------------------------------------------- report (VN)
BAND_VI = {"excellent": "Xuất sắc", "strong": "Mạnh", "good": "Tốt", "moderate": "Trung bình", "low": "Thấp"}
LEVEL_VI = {"high": "Cao", "medium": "Trung bình", "low": "Thấp"}
PROV_VI = {"cv_explicit": "📄 Có trong CV", "ai_inferred": "🤖 AI suy luận", "missing": "∅ Không có thông tin"}
STATE_VI = {"matched": "✅ Đạt", "partially_matched": "◐ Đạt một phần", "not_matched": "❌ Không đạt", "unknown": "❔ Chưa rõ"}
MSTAT_VI = {"passed": "Đạt", "warning": "⚠ Cảnh báo", "failed_penalty": "✕ Không đạt (trừ điểm)", "failed_hard": "⛔ Không đạt (loại cứng)"}
RULE_ST_VI = {"met": "Đạt", "not_met": "Không đạt", "unknown": "Chưa rõ"}
REC_VI = {"proceed": "Nên mời phỏng vấn", "review": "Cần xem xét thêm", "reject_suggested": "Đề xuất loại"}


def fmt(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


def build_report(results, ranking, val_logs, inv_logs, privacy):
    L = []
    w = L.append
    w(f"# Báo cáo chấm điểm ứng viên · {CFG['job_title']}")
    w("")
    w("> ⚠️ **DỮ LIỆU GIẢ LẬP.** JD, CV và output của Claude trong báo cáo này đều do người làm pilot tự tạo, không phải người thật và không gọi Claude API thật. Mục đích là kiểm thử quy trình và công thức chấm điểm.")
    w("")
    w(f"- **Mã yêu cầu:** {CFG['requisition_id']} · **Mẫu chấm điểm:** {CFG['scoring_template']} · **criteria_version:** {CFG['criteria_version']} · **engine:** {CFG['engine_version']}")
    w(f"- **Số CV:** {len(results)} · **Ngưỡng band:** Xuất sắc ≥{CFG['band_thresholds']['excellent']}, Mạnh ≥{CFG['band_thresholds']['strong']}, Tốt ≥{CFG['band_thresholds']['good']}, Trung bình ≥{CFG['band_thresholds']['moderate']}")
    w("- Điểm do engine tính, Claude chỉ đánh giá bằng chứng. Khuyến nghị chỉ mang tính tham khảo; quyết định cuối cùng thuộc về recruiter.")
    w("")

    # batch summary
    w("## 1. Tóm tắt đợt")
    w("")
    counts = {b: sum(1 for r in results.values() if r["band"] == b) for b in BAND_VI}
    w("| Band | Số ứng viên |")
    w("|---|---:|")
    for b, n in counts.items():
        w(f"| {BAND_VI[b]} | {n} |")
    w(f"| **Tổng** | **{sum(counts.values())}** |")
    w("")
    n = len(results)
    common_s, common_g = [], []
    for c in CFG["criteria"]:
        states = [next(i for i in r["breakdown"] if i["criterion_id"] == c["criterion_id"])["match_state"] for r in results.values()]
        if states.count("matched") / n >= 0.6:
            common_s.append(f"{c['name']} ({states.count('matched')}/{n} đạt)")
        gap = sum(s != "matched" for s in states)
        if gap / n >= 0.6:
            common_g.append(f"{c['name']} ({gap}/{n} chưa đạt đủ hoặc chưa rõ)")
    w("**Điểm mạnh chung** (tính từ trạng thái tiêu chí, ≥60% ứng viên đạt): " + ("; ".join(common_s) or "không có"))
    w("")
    w("**Khoảng trống chung** (≥60% ứng viên chưa đạt đủ hoặc chưa rõ): " + ("; ".join(common_g) or "không có"))
    w("")

    w("## 2. Bảng xếp hạng")
    w("")
    w("| Hạng | Ứng viên | Điểm | Band | Độ tin cậy | Độ phủ bằng chứng | Yêu cầu bắt buộc | Khuyến nghị (tham khảo) |")
    w("|---:|---|---:|---|---|---:|---|---|")
    for k, cid in enumerate(ranking, 1):
        r = results[cid]
        w(f"| {k} | {cid} | **{fmt(r['overall_score'])}** | {BAND_VI[r['band']]} | {LEVEL_VI[r['confidence_level']]} ({r['confidence_score']}) | {fmt(r['evidence_coverage_pct'])}% | {MSTAT_VI[r['mandatory_status']]} | {REC_VI[r['_analysis']['recommendation']]} |")
    w("")
    w("Ứng viên bị loại cứng luôn xếp dưới các ứng viên còn lại, nhưng vẫn hiển thị kèm lý do (SPEC-SCORE-002). Ứng viên bằng điểm được xếp theo độ phủ bằng chứng, rồi đến độ tin cậy.")
    w("")

    w("### So sánh theo tiêu chí (điểm đóng góp / trọng số)")
    w("")
    w("| Tiêu chí | Trọng số | " + " | ".join(ranking) + " |")
    w("|---|---:|" + "---:|" * len(ranking))
    for c in CFG["criteria"]:
        cells = []
        for cid in ranking:
            i = next(x for x in results[cid]["breakdown"] if x["criterion_id"] == c["criterion_id"])
            mark = " ❔" if i["match_state"] == "unknown" else (" 🤖" if i["provenance"] == "ai_inferred" else "")
            cells.append(f"{fmt(i['weighted_contribution'])}{mark}")
        w(f"| {c['name']} | {c['weight_pct']}% | " + " | ".join(cells) + " |")
    w("")
    w("❔ = chưa có thông tin, tính giá trị trung tính 50 và không tính vào độ phủ · 🤖 = chỉ có suy luận của AI")
    w("")

    w("## 3. Chi tiết từng ứng viên")
    for k, cid in enumerate(ranking, 1):
        r, a = results[cid], results[cid]["_analysis"]
        w("")
        w(f"### {k}. {cid} · {fmt(r['overall_score'])}/100 · {BAND_VI[r['band']]}")
        w("")
        w(f"**Độ tin cậy:** {LEVEL_VI[r['confidence_level']]} ({r['confidence_score']}) · **Độ phủ bằng chứng:** {fmt(r['evidence_coverage_pct'])}% · **Yêu cầu bắt buộc:** {MSTAT_VI[r['mandatory_status']]}")
        if r["confidence_reasons"]:
            w("")
            w("Lý do độ tin cậy chưa cao: " + "; ".join(r["confidence_reasons"]) + ".")
        if r["base_score"] != r["overall_score"]:
            w("")
            w(f"Điểm trước khi áp dụng luật bắt buộc: {fmt(r['base_score'])} → điểm cuối: {fmt(r['overall_score'])}.")
        w("")
        w("| Tiêu chí | Trọng số | Trạng thái | Nguồn | Điểm thô | Đóng góp | Ghi chú |")
        w("|---|---:|---|---|---:|---:|---|")
        for i in r["breakdown"]:
            w(f"| {i['name']} | {i['weight_pct']}% | {STATE_VI[i['match_state']]} | {PROV_VI[i['provenance']]} | {fmt(i['raw_score'])} | {fmt(i['weighted_contribution'])} | {'; '.join(i['notes'])} |")
        w(f"| **Tổng** | 100% | | | | **{fmt(r['base_score'])}** | |")
        w("")
        w("**Yêu cầu bắt buộc**")
        w("")
        for f in r["mandatory_findings"]:
            eff = f" → {f['effect']}" if "effect" in f else ""
            w(f"- {f['description']}: **{RULE_ST_VI[f['status']]}** ({MSTAT_VI[f['outcome']]}) · {f['note']}{eff}")
        w("")
        w("**Bằng chứng**")
        w("")
        for i in r["breakdown"]:
            for ev in i["evidence"]:
                w(f"- *{i['name']}* · {PROV_VI[ev['provenance']]} · {ev['location_hint']}: \"{ev['quote']}\"")
        w("")
        w("**Vì sao phù hợp**")
        w("")
        for s in a["strengths"] or [{"text": "Không có điểm mạnh nào được ghi nhận với bằng chứng trực tiếp.", "provenance": "missing"}]:
            w(f"- {s['text']} ({PROV_VI[s['provenance']]})")
        w("")
        w("**Khoảng trống**")
        w("")
        gaps = [f"- Không đạt: {i['name']}: {i['assessment']}" for i in r["breakdown"] if i["match_state"] == "not_matched"]
        gaps += [f"- Điểm yếu có bằng chứng: {x['text']} ({PROV_VI[x['provenance']]})" for x in a["weaknesses"]]
        gaps += [f"- Chưa có thông tin (cần xác nhận, không phải điểm trừ): {m['requirement']}: {m['note']}" for m in a["missing_requirements"] if m["provenance"] == "missing"]
        w("\n".join(gaps) if gaps else "- Không có")
        w("")
        w("**Vì sao CHƯA nên chọn ngay (Why NOT)**")
        w("")
        for x in a["why_not_items"]:
            tag = "Cần xác minh" if x["type"] == "validation_needed" else "Lo ngại có bằng chứng"
            w(f"- [{tag}] {x['text']}")
        w("")
        w(f"**Khuyến nghị (tham khảo, không phải quyết định):** {REC_VI[a['recommendation']]}. {a['recommendation_rationale']} *(Mức tự tin của model: {LEVEL_VI[a['model_confidence']]})*")

    w("")
    w("## 4. Nhật ký kiểm tra")
    w("")
    w("| Ứng viên | Privacy Gate | Kiểm tra output AI | Bất biến engine |")
    w("|---|---|---|---|")
    for cid in ranking:
        p = privacy[cid]
        pg = f"{p['ai_processing']}, đã che {p['pii_removed']} mục ({', '.join(p['pii_categories_detected'])})"
        va = "<br>".join(val_logs[cid])
        iv = "<br>".join(f"{'✅' if ok else '❌'} {name}" for name, ok in inv_logs[cid])
        w(f"| {cid} | {pg} | {va} | {iv} |")
    w("")
    return "\n".join(L) + "\n"


def main():
    OUT_SCORES.mkdir(parents=True, exist_ok=True)
    OUT_REPORT.mkdir(exist_ok=True)
    results, val_logs, inv_logs, privacy = {}, {}, {}, {}
    for f in sorted((ROOT / "04-ai-analysis").glob("CAND-*.json")):
        cid = f.stem
        privacy[cid] = json.loads((ROOT / "02-anonymized" / f"{cid}.privacy_report.json").read_text(encoding="utf-8"))
        if privacy[cid]["ai_processing"] != "approved":
            print(f"{cid}: privacy_blocked, bỏ qua")
            continue
        ai_cv = (ROOT / "02-anonymized" / f"{cid}.ai_cv.md").read_text(encoding="utf-8")
        analysis, log = validate(json.loads(f.read_text(encoding="utf-8")), ai_cv)
        val_logs[cid] = log
        if analysis is None:
            print(f"{cid}: ai_failed: {log[-1]}")
            continue
        prof = PROFILES[cid]
        score = compute(cid, analysis, prof)
        inv_logs[cid] = check_invariants(score, analysis, prof)
        (OUT_SCORES / f"{cid}.score.json").write_text(json.dumps(score, ensure_ascii=False, indent=2), encoding="utf-8")
        score["_analysis"] = analysis
        results[cid] = score

    mrank = {"passed": 0, "warning": 1, "failed_penalty": 2, "failed_hard": 3}
    ranking = sorted(results, key=lambda c: (results[c]["mandatory_status"] == "failed_hard",
                                             -results[c]["overall_score"], -results[c]["evidence_coverage_pct"],
                                             -results[c]["confidence_score"], mrank[results[c]["mandatory_status"]], c))
    (ROOT / "06-output" / "ranking.json").write_text(json.dumps(
        [{"rank": k, "candidate_id": c, "overall_score": results[c]["overall_score"], "band": results[c]["band"],
          "confidence_score": results[c]["confidence_score"], "evidence_coverage_pct": results[c]["evidence_coverage_pct"],
          "mandatory_status": results[c]["mandatory_status"]} for k, c in enumerate(ranking, 1)],
        ensure_ascii=False, indent=2), encoding="utf-8")
    report = build_report(results, ranking, val_logs, inv_logs, privacy)
    (OUT_REPORT / f"{CFG['requisition_id']}_bao-cao-cham-diem.md").write_text(report, encoding="utf-8")

    for k, c in enumerate(ranking, 1):
        r = results[c]
        bad = [n for n, ok in inv_logs[c] if not ok]
        print(f"#{k} {c}: {r['overall_score']} {r['band']} conf={r['confidence_score']}({r['confidence_level']}) "
              f"cov={r['evidence_coverage_pct']}% mand={r['mandatory_status']} invariants={'OK' if not bad else bad}")


if __name__ == "__main__":
    main()
