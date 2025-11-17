## Job Application Autofiller

A Python-based assistant that opens ATS application links (Workday, Greenhouse, Lever, Taleo) in a Playwright-driven browser, answers common application questions from a stored profile, and then prompts you to review outstanding questions before submitting the form.

### Features
- Structured profile schema covering personal info, work eligibility, experience, education, and custom short answers (`profiles/sample_profile.json`).
- Adapter system that understands the quirks of different job platforms and maps the common questions to DOM targets.
- Playwright-powered automation: launches a Chromium browser, fills recognized inputs, and keeps a log of what happened.
- Interactive CLI workflow that lists fields that could not be filled and lets you provide answers on the fly before triggering submission.

### Getting Started
#### Python CLI
1. **Install dependencies**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   playwright install chromium
   ```
2. **Create or edit a profile**
   ```bash
   cp profiles/sample_profile.json profiles/my_profile.json
   # edit the answers
   ```
3. **Run the autofiller**
   ```bash
   python cli.py \
     --profile profiles/my_profile.json \
     --no-headless \
     https://company.workdayjobs.com/en-US/careers/job/1234
   ```
   The CLI prints a summary of auto-filled questions, highlights anything that still needs input, and prompts you to confirm before submitting.

### Limitations & Next Steps
- **Selectors**: The adapters rely on best-effort heuristics (label keywords, placeholder text). You may need to extend the mappings (`autofiller/adapters/*.py`) to cover your specific company forms.
- **Custom questions**: Any site-specific prompts that are not part of the common schema will show up as “outstanding” and require manual answers.
- **Security**: Profile files are plaintext JSON. Add OS-level encryption/secrets management if you’re storing sensitive data.
- **Extensibility**: Add more adapters by subclassing `SiteAdapter` and registering them in `autofiller/adapter_registry.py`.

### Repository Layout
- `cli.py` – Typer-free CLI entry point using `argparse`.
- `autofiller/` – Core library code (profile loading, adapters, Playwright helpers).
- `profiles/` – JSON profile examples you can copy and customize.
- `extension/` – Chrome extension (Manifest V3) that injects an autofill panel directly into Workday/Greenhouse pages.

#### Chrome Extension (Experimental)
1. Open Chrome and navigate to `chrome://extensions`.
2. Enable **Developer mode**, click **Load unpacked**, and select the `extension/` directory.
3. Click the extension icon → “ATS Autofill” popup, edit/paste your JSON profile, and hit **Save profile**.
4. Visit a supported application page (Workday, Greenhouse, Lever, Taleo). A floating panel appears asking to auto-fill the form; press **Auto-fill now** to populate the common questions, then review any remaining items directly on the page.

The extension uses the same schema as the CLI, stores its profile via `chrome.storage`, and keeps all automation client-side—no data leaves your browser. Add more selectors to `extension/questions.js` if you encounter missing fields on new portals.
