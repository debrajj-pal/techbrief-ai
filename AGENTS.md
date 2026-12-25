# Repository Guidelines

## Project Structure

TechBrief AI keeps its Python modules in the repository root.

- `app.py` contains the Streamlit dashboard, inline CSS, mission history, and report exporters.
- `tools.py` handles live web search and fallback behavior.
- `agent.py` coordinates retrieval, Groq generation, and follow-up answers.
- `schemas.py` defines the Pydantic models `FindingItem` and `ResearchBrief`.

When changing a brief field, check the extraction prompt, dashboard, follow-up context, and all export formats for compatibility.

## Local Setup and Development

Run these PowerShell commands from the repository root.

1. `python -m venv venv` creates a local virtual environment.
2. `.\venv\Scripts\Activate.ps1` activates it.
3. `python -m pip install -r requirements.txt` installs dependencies.
4. The user configures GROQ_API_KEY in the root
   .env file manually. Agents must use .env.example
   for configuration references and must never
   inspect actual credentials.
5. `python -m streamlit run app.py` starts the dashboard. Live research requires internet access.

There is no separate build step.

## Coding Style and Naming

Use four spaces per indentation level. Follow the existing `snake_case` convention for functions and variables, `PascalCase` for models, and a leading underscore for internal helpers such as `_safe_latin1`. Add type hints and short docstrings to public functions. No formatter or linter is configured.

## Testing Guidelines

The repository has no automated test suite or coverage threshold. Run `python -m compileall -q app.py agent.py schemas.py tools.py` to check syntax, then smoke-test affected features in Streamlit.

Generate two briefs, switch between them in mission history, and verify that follow-up answers use the selected brief. For export changes, open the downloaded files and check headings, findings, and source links where applicable. For new automated tests, use `tests/test_<module>.py` and mock search and Groq calls.

## Commits and Pull Requests

Follow the Git history’s imperative style, as in `Add PDF/DOCX exports`. Keep each commit focused. In pull requests, describe the user-visible change, link related issues, and list verification steps and results. Include desktop and mobile screenshots for responsive layout changes.

## Security and Privacy Rules

- Never read, modify, delete, or print the contents of `.env` files.
- Never access or expose API keys, passwords, tokens, or credentials.
- Use `.env.example` for environment variable references.
- Never hardcode credentials into source code.
- Never run terminal commands that expose secrets.
- Ask for approval before installing dependencies or deleting files.
- Never commit or push changes to GitHub without explicit user approval.

## Agent Development Rules

- Analyze the existing codebase before making changes.
- Preserve existing working functionality.
- Provide an implementation plan before major architectural changes.
- Read `skills.md` before making any UI/UX changes.
- Follow the existing design system.
- Prioritize cost-efficient LLM usage.
- Never fabricate research findings, citations, or source URLs.
- Run relevant tests after modifying code.
- Explain all significant changes after implementation.