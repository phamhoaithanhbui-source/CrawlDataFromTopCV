import schedule
import time
import subprocess
from datetime import datetime

def run_crawler():
    print(f"\n🚀 Crawl start: {datetime.now()}")
    subprocess.run(["python", "crawler_once.py"])
    print(f"⏹ Crawl end: {datetime.now()}")

schedule.every(1).hours.do(run_crawler)

print("⏰ Scheduler running: crawl every 1 hour")

while True:
    schedule.run_pending()
    time.sleep(30)
