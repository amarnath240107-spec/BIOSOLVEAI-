# BioSolve AI — Research Platform

A local biomedical engineering knowledge-sharing application. No patient data or clinical use. The seeded problems and contributor names are illustrative, not real research results.

## Run on Windows (Python 3.10–3.12 recommended)
Extract the ZIP, open the folder in VS Code, and open a terminal:

    python -m pip install -r requirements.txt
    python app.py

Open http://localhost:8000. SQLite creates biosolve.db automatically. The Windows batch file is an alternative. Internet is required for installing packages. Stop with Ctrl+C.

## Enable real semantic embeddings
In PowerShell, before starting app.py:

    python -m pip install -r requirements-semantic.txt
    $env:BIOSOLVE_EMBEDDINGS = "semantic"
    python app.py

The first analysis downloads all-MiniLM-L6-v2 from Hugging Face; this may require significant dependency downloads. Default offline mode uses TF-IDF, a lexical baseline rather than a semantic transformer. DBSCAN uses cosine distance, min_samples=2, and illustrative epsilon thresholds (0.35 semantic, 0.70 baseline). Thresholds need evaluation. Similarity does not measure correctness.

## Enable live AI (optional, paid API usage may apply)
In PowerShell before starting the server:

    $env:OPENAI_API_KEY = "your-own-key"
    $env:OPENAI_MODEL = "gpt-4.1-mini"
    python app.py

Do not share your key. ChatGPT subscriptions do not include API credits. Without a key, seeded questions show clearly labelled demo reference responses; arbitrary questions show a configuration notice. Live requests send the problem text to the API; do not enter personal or patient data.

## Demo sequence
1. Explore the seeded ECG interference problem.
2. Create a local account, add a problem or contribute a solution, vote and add a comment.
3. Generate an AI solution (check the mode label).
4. Analyze solution clusters; explain vectorization, cosine similarity and DBSCAN. Inspect the similarity matrix. Enable the transformer mode for a true semantic demonstration.
5. Open Research roadmap and explain what is reserved for semester 8.

## Architecture
Browser (HTML/CSS/JavaScript) -> local Python HTTP API -> SQLite; scikit-learn clustering; optional Sentence Transformer; optional LLM API. The lightweight stack is intentionally different from the earlier React/FastAPI/PostgreSQL proposal to make the prototype easier to run locally.

## Next semester (not implemented)
AI/community disagreement detection, confidence scoring, evidence retrieval, expert review, labelled benchmark and quantitative evaluation.

## Limitations
Local educational prototype only. Not production hardened: no TLS, session expiry, rate limiting, moderation or password recovery. Demo content is synthetic. No model training or validated clinical performance is claimed. Delete biosolve.db while the server is stopped to reset local data. Do not claim semantic mode or live AI has been tested unless you run those modes yourself.

## AI–community disagreement module
Open a seeded problem and click Run comparative analysis. The reference is generated for this analysis; without an API key, seeded problems use a labelled demonstration reference, not live AI. To demonstrate a conflict, post the synthetic test answer `Do not use a notch filter.` on the ECG problem, then rerun. This is a test input, not engineering advice. The module detects explicit opposing recommendations for a small biomedical method vocabulary; vector similarity is displayed separately and is not confidence or correctness. Conditional statements, implicit contradictions and methods outside the vocabulary can be missed. No clinical validation has been performed. Run `python -m unittest test_disagreement` to verify baseline examples. Confidence scoring and expert review remain future work.

## Contact login
Register with a display name, email or phone number, and password. Indian 10-digit mobile numbers normalize to +91. Existing username login remains available. Database schema migrates automatically; back up biosolve.db before upgrading. Contact ownership is not verified; no OTP delivery, password recovery, or production authentication guarantees.

## Presentation-aligned edition
The case workspace follows slides 4–10 of BioSolve_AI_v2.pptx. Ranking uses summed net votes, then response count; each unclustered response is a separate candidate. The top three representatives are compared with the AI reference. Confidence calibration, evidence quality evaluation, missing-evidence inference and expert review remain future work; no mock percentages are displayed. Supporting references are text only, not file uploads. Email/mobile password authentication remains local and does not verify contact ownership.

## Expanded demo dataset
Three synthetic cases with seven responses each are inserted idempotently on startup (existing data is preserved). Open a case, generate the AI reference, analyze & rank solutions, then run comparative analysis. All clusters and unclustered individual approaches are displayed. TF-IDF DBSCAN uses cosine distance epsilon 0.60, min_samples 2; optional semantic mode is unchanged. Demo references are authored examples, not live AI output. Confidence and expert review remain future work.

## Practical case expansion
Three additional synthetic, real-world-inspired cases (wearable PPG during jogging, pulse oximeter motion artifacts on a bench simulator, and rehabilitation step counting) each contain seven demo responses and a labelled offline reference. Existing three cases remain. Seed initialization is idempotent by title/body/author. No actual patient records or clinical validation are included. The stance vocabulary includes the new methods; conditional disagreement is not evidence of a factual contradiction. Live AI requires OPENAI_API_KEY.

## Confidence edition
Six synthetic cases contain 5, 6, 7, 5, 6, 7 responses. Demo vote counts are deterministic pseudo-random values biased by manually assigned technical plausibility, not actual users or verified correctness. Live votes are stored separately. Comparison computes reference support = shared recommendation fraction × (1 − explicit disagreement fraction), across all responses, excluding votes. Uncertain responses receive no positive credit. This is an uncalibrated heuristic, not a probability of correctness. Expert review and calibration remain future work. Existing demo cases are reseeded; obsolete synthetic answers and their votes are removed, so back up your database before migration.

## Calibrated edition
Fresh databases contain four demo cases (MRI 7, smartwatch 5, pulse oximeter 6, rehabilitation sensor 7; 25 total answers). Existing ECG and EEG demo cases are archived rather than deleted, preserving data. Back up your database before upgrading.

The comparison panel reports raw support and a logistic (Platt-style) mapping fitted on 30 authored synthetic score/label pairs. Ten separate synthetic pairs provide a demonstration reliability table and Brier score. The labels are illustrative support judgements, not expert observations. Held-out Brier scores are 0.1623 raw and 0.1661 calibrated, so this experiment does not demonstrate improvement. Real expert-labelled recalibration and evaluation remain future work. Neither score estimates clinical correctness. Simulated votes are not used in the score.

## Presentation interface
Seeded contributors are displayed using fictional @handles, and sample cases use @biosolve_cases. The internal author markers are retained for database compatibility and idempotent seeding. The workspace explicitly identifies sample profiles, illustrative responses and simulated voting; these are not actual researchers or expert reviews. Semester labels are removed from the interface. Planned features remain labelled as unavailable.

### Automatic case analysis
Opening a case automatically clusters and ranks responses, requests the reference and comparison, and displays the calibrated support score. No manual analysis buttons are required. Cases without responses or a configured reference display an unavailable state. With a configured live API key, opening or refreshing a case can incur API charges. Seeded identities remain fictional and the workspace-wide sample-data notice is retained.

## Evidence submission
New answers require a typed evidence reference, explanation of relevance, technical reasoning and limitations. Backend rejects missing fields. Existing seeded answers are labelled as lacking evidence; no citations are fabricated. References are not independently verified, and current confidence/ranking formulas are unchanged. File upload and automated source verification are planned.

## Curated evidence update
Existing synthetic answers are backfilled at startup with literature context, a clickable source, reasoning and limitations. Weak answers receive counterevidence/context, not fabricated proof. No experimental uploads or independently verified results are claimed. Existing user submissions are untouched. Back up any existing database before migration.

## Diverse literature update
Each of the 25 seeded responses has a distinct curated publication link, relevance explanation and limitations. Existing seeded references are refreshed on startup; user-submitted evidence is not intentionally modified. Some papers provide indirect context or counterevidence, not proof of the claim. No PDF files are uploaded. Back up your database before migration.
