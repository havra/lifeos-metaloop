"""In-container scheduler: daily 06:30 PT (daily+reflect), Sunday 19:00 PT (weekly). Also serves API."""
import os, threading
from apscheduler.schedulers.blocking import BlockingScheduler
from . import config as C, daily, reflect, api
from metaloop import weekly

def main():
    tz = "America/Los_Angeles"
    s = BlockingScheduler(timezone=tz)
    s.add_job(lambda: (reflect.run(C.load()), daily.run(C.load())), "cron", hour=6, minute=30)
    s.add_job(lambda: weekly.run(C.load()), "cron", day_of_week="sun", hour=19, minute=0)
    threading.Thread(target=api.serve, kwargs={"port": int(os.environ.get("LIFEOS_API_PORT", 8787))}, daemon=True).start()
    print("lifeos scheduler up; API on :8787", flush=True); s.start()

if __name__ == "__main__": main()
