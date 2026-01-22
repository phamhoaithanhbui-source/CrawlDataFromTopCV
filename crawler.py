from playwright.sync_api import sync_playwright
import json
import pandas as pd
from bs4 import BeautifulSoup
from datetime import datetime

# =========================
# Utils
# =========================
def clean_html(html):
    if not html:
        return ""
    return BeautifulSoup(html, "html.parser").get_text(" ", strip=True)

# mốc thời gian cố định
BASE_DATE = datetime(2026, 1, 20)

def calc_remain_days(deadline_str):
    if not deadline_str:
        return None
    try:
        deadline = datetime.strptime(deadline_str, "%d/%m/%Y")
        return (deadline - BASE_DATE).days
    except:
        return None


# =========================
# 1. CRAWL BẰNG PLAYWRIGHT
# =========================
jobs_collected = {}

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    def handle_response(response):
        try:
            if response.request.resource_type == "xhr":
                data = response.json()
                if isinstance(data, dict) and "jobs" in data:
                    jobs = data["jobs"]
                    for j in jobs:
                        job_id = j.get("id")
                        if job_id:
                            jobs_collected[job_id] = j
                    print(f"✅ Total unique jobs: {len(jobs_collected)}")
        except:
            pass

    page.on("response", handle_response)

    # ❌ KHÔNG dùng networkidle
    page.goto("https://www.topcv.vn/viec-lam", wait_until="domcontentloaded")

    # scroll để load thêm job
    for _ in range(8):
        page.mouse.wheel(0, 8000)
        page.wait_for_timeout(30000)

    browser.close()

jobs = list(jobs_collected.values())

print(f"\n🎯 FINAL JOB COUNT: {len(jobs)}")

# lưu raw JSON (backup)
with open("jobs_raw.json", "w", encoding="utf-8") as f:
    json.dump(jobs, f, ensure_ascii=False, indent=2)


# =========================
# 2. CLEAN + BUILD DATAFRAME
# =========================
rows = []
for j in jobs:
    remain_days = calc_remain_days(j.get("deadline"))

    rows.append({
        "created_date": j.get("publish_from"),
        "title": j.get("title"),
        "company": j.get("company", {}).get("name"),
        "salary": j.get("salary"),
        "address": clean_html(j.get("address")),
        "experience": j.get("experience"),
        "deadline": j.get("deadline"),
        "remain_days": remain_days,
        "time": f"Còn {remain_days} ngày ứng tuyển" if remain_days is not None else None,
        "job_url": j.get("url"),
        "apply_url": j.get("url_tooltip_apply"),
        "description": clean_html(j.get("job_description")),
        "requirement": clean_html(j.get("job_requirement")),
        "benefit": clean_html(j.get("job_benefit")),
    })

df = pd.DataFrame(rows)
df.to_csv("topcv_jobs_clean.csv", index=False, encoding="utf-8-sig")

print(f"💾 Saved {len(df)} jobs → topcv_jobs_clean.csv")
