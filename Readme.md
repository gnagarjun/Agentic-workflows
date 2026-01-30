# Agentic Java Code Analysis & Automation Workflow

## Overview

This is an AI-powered automated code analysis and improvement system for the Spring PetClinic project. It uses a locally-running LLM (Mistral 7B via Ollama) to intelligently scan Java/Spring Boot codebases, identify issues, propose fixes, and generate comprehensive reports.

**Key Benefit:** Run sophisticated code analysis completely locally with no external API dependencies, ensuring code privacy and security.

## Architecture

The workflow operates in 5 sequential stages:

```
┌─────────────────┐
│  scan_repo      │  → Analyze repository for code smells, issues, performance problems
├─────────────────┤
│  plan_fixes     │  → Generate improvement plan based on findings
├─────────────────┤
│ implement_      │  → Apply proposed changes (dry-run mode by default)
│ changes         │
├─────────────────┤
│  review_diff    │  → Review and validate changes
├─────────────────┤
│  generate_pr    │  → Generate PR description and summary
├─────────────────┤
│  mvn test       │  → Run Maven tests to validate changes
└─────────────────┘
```

Each stage receives the output of the previous stage, creating a continuous improvement feedback loop.

## Tech Stack

- **Language:** Python 3.11+
- **LLM:** Mistral 7B Instruct (via Ollama)
- **LLM Framework:** Direct HTTP API calls to Ollama
- **Build Tool:** Maven (Java)
- **Runtime:** Spring Boot 3.x
- **Storage:** JSON-based logging and results
- **Execution:** Local subprocess management

## Prerequisites

### System Requirements
- macOS (or Linux/Windows with appropriate Ollama distribution)
- 8GB+ RAM (recommended for 7B model)
- 10GB+ disk space (for model storage)
- Python 3.11+
- Java 17+
- Maven 3.8+

### Software Installation

#### 1. Ollama (Local LLM Runtime)

**macOS:**
```bash
# Option A: Download DMG from ollama.ai
# Then drag Ollama.app to Applications folder

# Option B: Using Homebrew
brew install ollama

# Verify installation
ollama --version
```

**Linux/Other:**
Visit https://ollama.ai for platform-specific installers.

#### 2. Python Virtual Environment

```bash
cd /Users/nagarjungopalaswamy/code/AI-Agent-Workflow/spring-petclinic

# Create virtual environment
python3.11 -m venv agenticFlowVenv

# Activate it
source agenticFlowVenv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install requests
```

#### 3. Spring PetClinic (Java Project)

Spring PetClinic Java project used for analysis : https://github.com/spring-projects/spring-petclinic

```bash
# Already in the repo, but ensure dependencies are installed
mvn clean install -DskipTests
```

## Setup Instructions

### Step 1: Start Ollama Server

Open a **new terminal** and start the Ollama service:

```bash
# Start Ollama app
open /Applications/Ollama.app
```

Or if using Homebrew:
```bash
ollama serve
```

The server will start on `http://localhost:11434`.

### Step 2: Pull the Mistral Model

In **another terminal**, pull the Mistral 7B Instruct model:

```bash
ollama pull mistral:7b-instruct
```

This downloads ~4GB and may take 5-10 minutes depending on your internet connection.

Verify the model is available:
```bash
curl http://localhost:11434/api/tags

# Expected response includes:
# {"models":[{"name":"mistral:7b-instruct",...}]}
```

### Step 3: Prepare Prompts

Ensure the following prompt files exist in `agentic/prompts/`:

- scan_repo.md - Repository analysis prompt
- `plan_fixes.md` - Fix planning prompt
- `implement_changes.md` - Change implementation prompt
- `review_diff.md` - Diff review prompt
- `generate_pr.md` - PR generation prompt

Example prompt structure (scan_repo.md):
```markdown
You are a senior Java backend engineer.

Scan this repository and identify:
- code smells
- missing tests
- performance issues
- API design problems
- observability gaps

Return STRICT JSON:
{
  "issues": [
    {"file": "...", "problem": "...", "severity": "low|medium|high"}
  ]
}
```

### Step 4: Activate Virtual Environment

```bash
cd /Users/nagarjungopalaswamy/code/AI-Agent-Workflow/spring-petclinic
source agenticFlowVenv/bin/activate
```

## Running the Workflow

### Basic Execution

```bash
python3.11 agentic/controller.py
```

### With Dry-Run (Recommended for first run)

Edit controller.py and set:
```python
DRY_RUN = True  # Changes won't be executed, only logged
```

Then run:
```bash
python3.11 agentic/controller.py
```

### Output

The workflow generates:

1. **Console Output:** Real-time progress with debug information
2. **Log Files:** JSON results in `agentic/logs/`
   - `scan_repo_TIMESTAMP.json` - Repository issues found
   - `plan_fixes_TIMESTAMP.json` - Proposed fixes
   - `implement_changes_TIMESTAMP.json` - Changes to apply
   - `review_diff_TIMESTAMP.json` - Diff review
   - `generate_pr_TIMESTAMP.json` - PR description
   - `mvn_test_TIMESTAMP.json` - Test results

## Configuration

### Controller Configuration (controller.py)

```python
# LLM Model
MODEL_ID = "mistral:7b-instruct"  # Can change to other Ollama models

# Ollama API endpoint
OLLAMA_URL = "http://localhost:11434/api/generate"

# LLM Parameters
temperature = 0.3  # Lower = more deterministic, Higher = more creative
max_new_tokens = 2048  # Maximum response length

# Guardrails
DRY_RUN = True  # Execute in dry-run mode (no actual changes)
MAX_CHANGES_ALLOWED = 100  # Maximum changes to approve
```

### Available Ollama Models

Other models you can use instead of Mistral:

- `mistral:7b-instruct` - Fast, good general purpose (recommended)
- `neural-chat:7b` - Chat-optimized, good for code
- `codellama:7b-instruct` - Specialized for code analysis
- `llama2:7b-chat` - Meta's Llama 2
- `phi:2.7b` - Lightweight option for slower machines

Pull any of these:
```bash
ollama pull codellama:7b-instruct
ollama pull neural-chat:7b
```

Then update `MODEL_ID` in controller.py.

## Workflow Stages Explained

### Stage 1: scan_repo
- **Purpose:** Analyze the codebase for issues
- **Input:** Repository structure and code files
- **Output:** JSON list of identified issues with severity levels
- **LLM Task:** Code quality analysis

### Stage 2: plan_fixes
- **Purpose:** Create a prioritized plan to fix issues
- **Input:** Issues from scan_repo stage
- **Output:** Structured list of fixes with implementation steps
- **LLM Task:** Planning and prioritization

### Stage 3: implement_changes
- **Purpose:** Generate code changes
- **Input:** Fix plan
- **Output:** Code modifications (patches/diffs)
- **LLM Task:** Code generation
- **Safeguard:** Dry-run mode by default

### Stage 4: review_diff
- **Purpose:** Review proposed changes for safety and correctness
- **Input:** Generated code changes
- **Output:** Validation report and final approval
- **LLM Task:** Code review

### Stage 5: generate_pr
- **Purpose:** Create pull request description
- **Input:** All previous results
- **Output:** PR title, description, and change summary
- **LLM Task:** Technical writing

### Stage 6: mvn test
- **Purpose:** Validate changes don't break existing tests
- **Input:** Java project
- **Output:** Test results
- **Safeguard:** Fails if tests don't pass

## Managing Ollama

### Start Ollama
```bash
open /Applications/Ollama.app
```

### Stop Ollama
```bash
killall -9 ollama
```

### Check Status
```bash
curl http://localhost:11434/api/tags
```

### View Running Models
```bash
ollama list
```

### Delete a Model
```bash
ollama rm mistral:7b-instruct
```

## Troubleshooting

### Error: "Cannot connect to Ollama"
```bash
# Verify Ollama is running
curl http://localhost:11434/api/tags

# If not, start it
open /Applications/Ollama.app

# Wait 10 seconds for startup
sleep 10
```

### Error: "Model not found"
```bash
# Pull the model
ollama pull mistral:7b-instruct

# Verify it's available
ollama list
```

### Error: "No module named 'requests'"
```bash
# Activate venv and install
source agenticFlowVenv/bin/activate
pip install requests
```

### Error: "Connection refused" (Port 11434)
```bash
# Check if something else is using the port
lsof -i :11434

# Kill any conflicting processes
kill -9 <PID>

# Restart Ollama
open /Applications/Ollama.app
```

### Slow Response Times
- Machine may be underpowered for 7B model
- Try smaller model: `phi:2.7b` (lighter but less capable)
- Or use quantized version: `mistral:7b-instruct-q2_K` (faster, lower quality)

### Memory Issues
```bash
# Monitor memory while running
top -l 1 | grep Ollama

# If OOM, try smaller model or increase swap
```

## Advanced Usage

### Using Different Models

```bash
# Pull a different model
ollama pull codellama:7b-instruct

# Edit controller.py
MODEL_ID = "codellama:7b-instruct"

# Run
python3.11 agentic/controller.py
```

### Enable Actual Changes (Dry-Run Off)

```python
# In agentic/controller.py
DRY_RUN = False  # ⚠️ Actually executes Maven commands

# Then run
python3.11 agentic/controller.py
```

### Add Custom Prompts

1. Create new file: `agentic/prompts/my_analysis.md`
2. Add to steps in controller.py:
   ```python
   steps = [
       "scan_repo",
       "my_analysis",  # New step
       "plan_fixes",
       ...
   ]
   ```
3. Run workflow

### Integrate with CI/CD

```bash
#!/bin/bash
# .github/workflows/agentic-analysis.yml or similar

set -e
cd spring-petclinic

# Setup
source agenticFlowVenv/bin/activate

# Ensure Ollama is running
curl http://localhost:11434/api/tags || (open /Applications/Ollama.app && sleep 10)

# Run analysis
python3.11 agentic/controller.py

# Upload results
# ... upload agentic/logs/ to artifact storage
```

## Performance Benchmarks

| Model | Speed | Quality | Memory | Disk |
|-------|-------|---------|--------|------|
| phi:2.7b | Very Fast | Fair | 1.5GB | 2GB |
| mistral:7b-instruct | Fast | Very Good | 4GB | 4.5GB |
| codellama:7b-instruct | Fast | Excellent | 4GB | 4.5GB |
| llama2:13b | Slow | Excellent | 7GB | 8GB |

## Resume Highlights

**Agentic Java Code Analysis & Automation Workflow**

- Engineered AI-powered automated code analysis system for Spring PetClinic using local LLM (Mistral 7B)
- Implemented 5-stage agentic workflow: repository scanning → planning → implementation → review → PR generation
- Integrated Ollama for local model inference, eliminating external API dependencies while ensuring code privacy
- Built robust error handling, guardrails, and JSON-based audit logging system
- Demonstrates prompt engineering, LLM integration, Python backend development, and workflow automation

**Technologies:** Python, LangChain, Ollama, Mistral LLM, REST APIs, Spring Boot, Maven, JSON logging

## Quick Reference

```bash
# Complete setup and run
brew install ollama
ollama pull mistral:7b-instruct
cd /Users/nagarjungopalaswamy/code/AI-Agent-Workflow/spring-petclinic
python3.11 -m venv agenticFlowVenv
source agenticFlowVenv/bin/activate
pip install requests
open /Applications/Ollama.app
sleep 5
python3.11 agentic/controller.py
```

## Support

For issues:
- Check Ollama status: `curl http://localhost:11434/api/tags`
- Review logs: `ls -la agentic/logs/`
- Check memory: `top -l 1 | grep Ollama`
- Restart everything: Kill Ollama, restart, re-run script
