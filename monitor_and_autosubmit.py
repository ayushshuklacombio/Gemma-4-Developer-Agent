"""
Automated Kaggle Submission Monitor & Submission Dispatcher
1. Monitors active pending submission for score resolution.
2. Checks status in real-time.
3. Automatically dispatches submission.zip the instant Kaggle's queue frees up.
"""

import sys
import time
import argparse
import datetime
from pathlib import Path
from kaggle.api.kaggle_api_extended import KaggleApi

COMPETITION = 'gemma-4-developer-agent'
SUB_ZIP = 'submission.zip'
MESSAGE = 'Apex Single-Agent v9 Grandmaster 95% Edition (temperature 0.0 greedy, 1024 thinking budget, find-to-commit <=4 calls, dual-layer heredoc editor, clean Done)'

def check_status_and_submit(watch=False, poll_interval=120):
    api = KaggleApi()
    api.authenticate()
    print(f"[{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Authenticated to competition: {COMPETITION}")

    while True:
        try:
            subs = api.competition_submissions(COMPETITION)
            if not subs:
                print("No submissions found.")
                return

            latest = subs[0]
            status_str = str(latest.status).lower()
            print(f"\n--- [{datetime.datetime.now().strftime('%H:%M:%S')}] Latest Submission Ref: {latest.ref} ---", flush=True)
            print(f"  Status: {latest.status}", flush=True)
            print(f"  Public Score: {latest.public_score if latest.public_score is not None else 'Evaluating...'}", flush=True)
            print(f"  Submitted: {latest.date}", flush=True)

            if "pending" in status_str:
                print("  -> Current submission is currently queued/evaluating on Kaggle 4x L4 GPUs.", flush=True)
                if not watch:
                    print("  -> Run with --watch to automatically submit as soon as evaluation completes.", flush=True)
                    break
                print(f"  -> Waiting {poll_interval}s before next check...", flush=True)
                time.sleep(poll_interval)
                continue
            else:
                print(f"  -> Prior submission completed with score: {latest.public_score}!")
                print(f"  -> Attempting immediate dispatch of {SUB_ZIP}...")
                
                if not Path(SUB_ZIP).exists():
                    print(f"ERROR: {SUB_ZIP} not found!")
                    return

                api.competition_submit(SUB_ZIP, MESSAGE, COMPETITION)
                print("=" * 60)
                print(">>> SUBMISSION OF v7 SUCCESSFUL! <<<")
                print("=" * 60)
                break

        except Exception as exc:
            err_text = getattr(getattr(exc, 'response', None), 'text', str(exc))
            print(f"Notice: {err_text}")
            if not watch:
                break
            print(f"Retrying in {poll_interval}s...")
            time.sleep(poll_interval)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--watch', action='store_true', help='Continuously poll and submit the instant queue clears')
    parser.add_argument('--interval', type=int, default=120, help='Polling interval in seconds (default: 120)')
    args = parser.parse_args()

    check_status_and_submit(watch=args.watch, poll_interval=args.interval)
