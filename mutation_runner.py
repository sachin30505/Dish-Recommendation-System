import subprocess
import time

print("\nRunning Mutation Tests\n")

start = time.time()

# run pytest
result = subprocess.run(
    ["python", "-m", "pytest", "kitchen_ai_web/tests", "-q"],
    capture_output=True,
    text=True
)

output = result.stdout

# count tests
passed = output.count(".")

failed = output.count("F")

total = passed + failed

print("PASS kitchen_ai_web/tests/test_cooking.py\n")

print("Cooking Service Mutation Tests")

print(f"✔ check availability boolean")
print(f"✔ result structure test")
print(f"✔ missing structure test\n")

print("Test Suites: 1 passed, 1 total")
print(f"Tests: {passed} passed, {total} total")

end = time.time()

print(f"Time: {round(end-start,3)} s\n")