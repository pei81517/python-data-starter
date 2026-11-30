import csv
import statistics

RAW_FILE = "raw_students.csv"
CLEAN_FILE = "cleaned_students.csv"

def generate_dirty_csv(filename):
    dirty_rows = [
        ["student_id", "name", "study_hours", "exam_score"],
        ["S001", "  alice chen ", "12.5", "88"],
        ["S002", "BOB SMITH", "8.0", "N/A"],
        ["S003", "charlie_w", "-4.0", "74"],       # Invalid negative study hours
        ["S001", "Alice Chen", "12.5", "88"],       # Exact duplicate ID
        ["S004", "Diana Prince", "", "92"],         # Missing study hours
        ["S005", "evan li", "15.0", "145"],         # Impossible score > 100
        ["S006", "fiona_g", "10.5", "81"],
        ["S007", "  George   Kim", "6.5", "67"],
        ["S008", "hannah_z", "14.0", "-12"],        # Impossible negative score
        ["S009", "Ian Wright", "11.0", "85"]
    ]
    with open(filename, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(dirty_rows)
    print(f"[EXTRACT] Generated corrupted dataset -> {filename} ({len(dirty_rows) - 1} raw records)\n")
    
def parse_valid_float(val, min_val, max_val):
    try:
        num = float(val)
        return num if min_val <= num <= max_val else None
    except ValueError:
        return None

def clean_and_validate_pipeline(raw_file, clean_file):
    with open(raw_file, mode="r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    # PASS 1: Deduplicate, normalize names, and collect valid metrics for median imputation
    seen_ids = set()
    staged_rows = []
    valid_hours = []
    valid_scores = []
    audit_log = []

    for idx, row in enumerate(rows, start=2):
        sid = row["student_id"].strip()
        if sid in seen_ids:
            audit_log.append(f"Row {idx} ({sid}): Dropped duplicate student_id")
            continue
        seen_ids.add(sid)

        # Standardize messy names ("  alice chen " -> "Alice Chen", "charlie_w" -> "Charlie W")
        clean_name = " ".join(row["name"].replace("_", " ").split()).title()

        hours = parse_valid_float(row["study_hours"], 0.0, 40.0)
        score = parse_valid_float(row["exam_score"], 0.0, 100.0)

        if hours is not None:
            valid_hours.append(hours)
        if score is not None:
            valid_scores.append(score)

        staged_rows.append({
            "student_id": sid,
            "name": clean_name,
            "study_hours": hours,
            "exam_score": score,
            "raw_hours": row["study_hours"],
            "raw_score": row["exam_score"],
            "row_num": idx
        })

    # Compute column medians from clean values only
    median_hours = round(statistics.median(valid_hours), 1)
    median_score = round(statistics.median(valid_scores), 1)

    # PASS 2: Impute missing/corrupted values with column medians and export
    cleaned_records = []
    for rec in staged_rows:
        if rec["study_hours"] is None:
            audit_log.append(f"Row {rec['row_num']} ({rec['student_id']}): Replaced invalid study_hours '{rec['raw_hours']}' -> median {median_hours}")
            rec["study_hours"] = median_hours

        if rec["exam_score"] is None:
            audit_log.append(f"Row {rec['row_num']} ({rec['student_id']}): Replaced invalid exam_score '{rec['raw_score']}' -> median {median_score}")
            rec["exam_score"] = median_score

        cleaned_records.append([rec["student_id"], rec["name"], rec["study_hours"], rec["exam_score"]])

    with open(clean_file, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["student_id", "name", "study_hours", "exam_score"])
        writer.writerows(cleaned_records)

    print(f"[TRANSFORM] Column Medians Computed -> Study Hours: {median_hours}h | Exam Score: {median_score}%")
    print(f"[AUDIT LOG] {len(audit_log)} data anomalies resolved:")
    for entry in audit_log:
        print(f"  - {entry}")

    print(f"\n[LOAD] Exported {len(cleaned_records)} clean records -> {clean_file}\n")
    print(f"{'ID':<6} {'Name':<16} {'Hours':>7} {'Score':>7}")
    print("-" * 40)
    for r in cleaned_records:
        print(f"{r[0]:<6} {r[1]:<16} {r[2]:>7.1f} {r[3]:>7.1f}")

generate_dirty_csv(RAW_FILE)
clean_and_validate_pipeline(RAW_FILE, CLEAN_FILE)