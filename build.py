"""Validate public records and rebuild the queryable snapshot. Python 3.9+."""
import csv
import datetime
import math
import os
from pathlib import Path
import sqlite3
import statistics
import tempfile

ROOT = Path(__file__).resolve().parent
FIELDS = {
    "measurements": "id date time_cst provider region environment latency_type latency_ms download unit upload_mbps lost sent availability_pct window notes source",
    "availability": "date provider listed connected target confirmed scope source",
    "https_trials": "measurement_id node round_no outcome elapsed_ms",
}
KEYS = {"measurements": "id", "availability": "date,provider,target", "https_trials": "measurement_id,round_no"}
INT = set("lost sent listed connected confirmed round_no elapsed_ms".split())
REAL = set("latency_ms download upload_mbps availability_pct".split())


def validate(table, row):
    for key, value in row.items():
        if key in INT | REAL and value:
            number = (int if key in INT else float)(value)
            if number < 0 or not math.isfinite(number):
                raise ValueError(key)
    if table == "https_trials":
        if not row["measurement_id"] or not row["node"] or int(row["round_no"]) < 1:
            raise ValueError("缺少记录 ID、节点或有效轮次")
        if row["outcome"] not in ("通过", "未通过") or (row["outcome"] == "通过") != bool(row["elapsed_ms"]):
            raise ValueError("仅通过的请求填写耗时")
        return
    if not all(row[k] for k in ("provider", "date", "source")) or not row["source"].startswith("https://"):
        raise ValueError("缺少服务名、日期或公开来源")
    datetime.date.fromisoformat(row["date"])
    if table == "availability":
        if not (0 <= int(row["confirmed"]) <= int(row["connected"]) <= int(row["listed"])) or not row["target"]:
            raise ValueError("平台计数无效")
        return
    if row["time_cst"]:
        datetime.datetime.strptime(row["time_cst"], "%H:%M")
    if not row["id"] or not any(row[k] for k in ("latency_ms","download","sent","availability_pct")):
        raise ValueError("缺少 ID 或数据")
    if (row["download"] and row["unit"] not in ("Mbps", "MB/s")) or (not row["download"] and row["unit"]):
        raise ValueError("下载单位错误")
    if bool(row["latency_ms"]) != bool(row["latency_type"]):
        raise ValueError("延迟口径缺失")
    if row["sent"] or row["lost"]:
        if not 0 <= int(row["lost"]) <= int(row["sent"]) or int(row["sent"]) == 0:
            raise ValueError("探测次数无效")
    if bool(row["availability_pct"]) != bool(row["window"]) or float(row["availability_pct"] or 0) > 100:
        raise ValueError("可用率或窗口异常")


def build(path):
    db = sqlite3.connect(path)
    try:
        db.execute("PRAGMA foreign_keys = ON")
        for table, fields in FIELDS.items():
            cols = fields.split()
            schema = [k + (" INTEGER" if k in INT else " REAL" if k in REAL else " TEXT") for k in cols]
            if table == "https_trials":
                schema.append("FOREIGN KEY(measurement_id) REFERENCES measurements(id)")
            db.execute(f"CREATE TABLE {table} ({','.join(schema)}, PRIMARY KEY({KEYS[table]}))")
            with (ROOT / "data" / (table+".csv")).open(encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                if reader.fieldnames != cols:
                    raise ValueError(table+" 表头不匹配")
                for i, row in enumerate(reader, 2):
                    if None in row or None in row.values():
                        raise ValueError(f"{table}:{i} 列数错误")
                    try:
                        validate(table,row)
                    except ValueError as error:
                        raise ValueError(f"{table}:{i} {error}") from error
                    db.execute(f"INSERT INTO {table} VALUES ({','.join('?' for _ in cols)})", [row[k] or None for k in cols])
        for mid, median_ms in db.execute("""SELECT DISTINCT m.id, m.latency_ms
                FROM measurements m JOIN https_trials t ON t.measurement_id = m.id"""):
            trials = db.execute("SELECT node, elapsed_ms FROM https_trials WHERE measurement_id=?", (mid,)).fetchall()
            times = [ms for _, ms in trials if ms is not None]
            if len({node for node, _ in trials}) != 1 or (statistics.median(times) if times else None) != median_ms:
                raise ValueError(f"记录 {mid} 的节点或中位耗时与明细不符")
        db.execute("""CREATE VIEW history AS SELECT *,
            ROUND(download * CASE unit WHEN 'MB/s' THEN 8 ELSE 1 END, 3) AS download_mbps,
            ROUND(100.0*lost/sent,2) AS loss_pct FROM measurements""")
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        path = Path(tmp) / "airport.sqlite"
        build(path)
        os.replace(path, ROOT / path.name)
    print("OK · airport.sqlite")
