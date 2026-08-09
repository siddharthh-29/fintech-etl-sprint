import concurrent.futures
import time
import requests

API_URL = "http://127.0.0.1:8000/api/v1/screener?min_roe=10"


def hit_endpoint():
  start = time.time()
  try:
    response = requests.get(API_URL, timeout=5)
    duration = time.time() - start
    return response.status_code, duration
  except Exception as e:
    return str(e), 0.0


def run_load_test():
  print("Starting load test: 10 concurrent requests to /api/v1/screener...")
  start_total = time.time()

  with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
    futures = [executor.submit(hit_endpoint) for _ in range(10)]
    results = [f.result() for f in concurrent.futures.as_completed(futures)]

  total_duration = time.time() - start_total
  print(f"All 10 requests completed in {total_duration:.4f} seconds.")

  for i, (status, duration) in enumerate(results):
    print(f"Request {i+1}: Status = {status}, Duration = {duration:.4f}s")

  if total_duration < 10.0:
    print("LOAD TEST PASSED: Completed within the 10-second threshold.")
  else:
    print("LOAD TEST WARNING: Exceeded 10 seconds threshold.")


if __name__ == "__main__":
  run_load_test()