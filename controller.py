import requests
import json
import subprocess
import traceback
from datetime import datetime
from pathlib import Path
from typing import Any

# =========================================================
# CONFIG
# =========================================================
MODEL_ID = "mistral:7b-instruct"
OLLAMA_URL = "http://localhost:11434/api/generate"

BASE_DIR = Path(__file__).parent.parent
PROMPT_DIR = BASE_DIR / "agentic" / "prompts"
LOG_DIR = BASE_DIR / "agentic" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# =========================================================
# LLM
# =========================================================
def run_llm(prompt: str) -> str:
    """Call local Ollama Mistral model."""
    try:
        print(f"[DEBUG] Sending prompt to Ollama ({MODEL_ID})...")
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_ID,
                "prompt": prompt,
                "stream": False,
                "temperature": 0.3,
            },
            timeout=300
        )
        
        if response.status_code != 200:
            error = f"Ollama error: {response.status_code} - {response.text}"
            print(f"[ERROR] {error}")
            return error
        
        result = response.json().get('response', '')
        if not result or result.strip() == '':
            print(f"[WARN] Empty response from model")
            return "No response generated"
        
        print(f"[DEBUG] Got response ({len(result)} chars)")
        return result
    except requests.exceptions.ConnectionError:
        error = "Cannot connect to Ollama. Make sure Ollama is running: open /Applications/Ollama.app"
        print(f"[ERROR] {error}")
        return error
    except Exception as e:
        print(f"[ERROR] {traceback.format_exc()}")
        return f"LLM Error: {str(e)}"

# =========================================================
# UTILITIES
# =========================================================
def load_prompt(name: str) -> str:
    """Load prompt file from disk."""
    path = PROMPT_DIR / f"{name}.md"
    if not path.exists():
        raise FileNotFoundError(f"Prompt file not found: {path}")
    content = path.read_text()
    print(f"[INFO] Loaded prompt: {name} ({len(content)} chars)")
    return content

def log_step(step: str, data: Any):
    """Log step output to JSON file."""
    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    path = LOG_DIR / f"{step}_{ts}.json"
    with open(path, "w") as f:
        json.dump({"step": step, "timestamp": ts, "output": data}, f, indent=2)
    print(f"[✓] {step} logged → {path}")

def run_cmd(cmd: str) -> str:
    """Run shell command and return output."""
    print(f"[RUN] {cmd}")
    try:
        result = subprocess.check_output(
            cmd, shell=True, stderr=subprocess.STDOUT, timeout=120
        ).decode()
        return result
    except subprocess.CalledProcessError as e:
        return f"Command failed with code {e.returncode}: {e.output.decode()}"
    except subprocess.TimeoutExpired:
        return "Command timed out after 120 seconds"

# =========================================================
# WORKFLOW
# =========================================================
def main():
    print("\n" + "="*60)
    print("=== AGENTIC JAVA WORKFLOW STARTED ===")
    print("="*60)
    print(f"Model: {MODEL_ID}")
    print(f"Ollama URL: {OLLAMA_URL}")
    print(f"Prompts: {PROMPT_DIR}")
    print(f"Logs: {LOG_DIR}\n")

    steps = [
        "scan_repo",
        "plan_fixes",
        "implement_changes",
        "review_diff",
        "generate_pr"
    ]

    results = {}

    # Process each workflow step
    for step in steps:
        try:
            print(f"\n[STEP] Processing: {step}")
            print("-" * 60)
            prompt = load_prompt(step)
            output = run_llm(prompt)
            results[step] = output
            log_step(step, output)
            print()
        except Exception as e:
            error_msg = f"Error in step {step}: {str(e)}"
            print(f"[ERROR] {error_msg}")
            print(f"[TRACEBACK]\n{traceback.format_exc()}")
            results[step] = error_msg
            log_step(f"{step}_error", error_msg)

    # Run Maven tests
    print(f"\n[STEP] Running Maven tests")
    print("-" * 60)
    try:
        test_out = run_cmd("mvn clean test")
        log_step("mvn_test", test_out)
    except Exception as e:
        error_msg = f"Maven test failed: {str(e)}"
        print(f"[ERROR] {error_msg}")
        log_step("mvn_test_failed", error_msg)

    print("\n" + "="*60)
    print("=== WORKFLOW COMPLETE ===")
    print("="*60)
    print(f"Results saved to: {LOG_DIR}\n")

if __name__ == "__main__":
    main()