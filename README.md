# RxSignal: Autonomous Pharmacovigilance & Drug Safety Triage Agent

An agentic pharmacovigilance pipeline built with Hugging Face **`smolagents`** that automates post-market drug safety signal detection and polypharmacy interaction checks.

### Why `CodeAgent` for Drug Safety?
Standard LLM chatbots struggle with biomedical data due to entity fragmentation and arithmetic hallucinations. **RxSignal** solves this by decoupling reasoning from computation:
* **Ontology Normalization:** Resolves brand names, salts, and synonyms to standardized RxCUI and generic ingredients via the **NIH RxNorm REST API**.
* **Deterministic Disproportionality Math:** Writes and executes sandboxed Python code to query **openFDA (FAERS)** and calculate Proportional Reporting Ratios (PRR) across co-administered medications.
* **Label Verification:** Cross-references emerging adverse event spikes against official **FDA Structured Product Labeling (SPL)** warnings to distinguish known side effects from novel safety signals.
* **Auditable Execution:** Logs every generated Python snippet and API query alongside the final report for full clinical reproducibility.
