# HF Agents Course, Unit 4 agent

A small smolagents CodeAgent (web search + page visit + Python) for the GAIA level 1 subset
used by the Hugging Face Agents Course final assignment.

## Run

    pip install -r requirements.txt
    export MODEL_ID="gpt-4o"            # any litellm model id
    export OPENAI_API_KEY=...           # key for that provider
    python run.py                       # writes answers.json (resumable)

## Submit

    export HF_USERNAME="Jaideep-shitole"
    export AGENT_CODE_URL="https://github.com/jdshitole/agents-course-unit4"
    python run.py --submit
