# How this project helps companies — value case and competitor comparison

> This answers the professor's question "How will your project help companies?"
> Rule: every external figure below has a source. Every claim about *our* product must come from our own measured results in `eval/results/`. Until those exist, claims are written as hypotheses.
> Researched Nov 2026. Re-check prices and product status before the final presentation, because these tools change fast.

## 1. The problem, with evidence

| Evidence | Source |
|---|---|
| Developers spend **~58% of their time on program comprehension**. Field study of 78 professionals, 3,148 working hours (Xia et al., IEEE TSE 2018). | [ANU research portal](https://researchportalplus.anu.edu.au/en/publications/measuring-program-comprehension-a-large-scale-field-study-with-pr/) |
| **>60%** of developers spend **≥30 min/day searching for solutions**, and 1 in 4 spend ≥60 min. 53% say waiting on answers disrupts their workflow. | [Stack Overflow 2024 survey insights](https://stackoverflow.co/teams/resources/your-developers-deserve-better-insights-from-the-2024-developer-survey) |
| **3 in 4** developers answer questions they have answered before. For **30%**, knowledge silos hurt productivity 10+ times a week. | same |
| **84%** use or plan to use AI tools, but only **29% trust AI output to be accurate** (down from 40%). 46% actively distrust it. | [Stack Overflow 2025 survey for leaders](https://stackoverflow.co/internal/resources/2025-stack-overflow-developer-survey-for-leaders/ai-adoption/) |

**What this means for the product:** companies already pay for AI coding tools, but developers don't trust the answers. The gap is **trustworthy, evidence-backed answers about *why* code is the way it is**. That is exactly what this platform does: every answer cites the file, line range, commit SHA, PR or issue.

## 2. Company problems → platform features → how we prove it

| Company problem | Feature | Metric we measure (not claim) |
|---|---|---|
| Slow onboarding to unfamiliar code | Repo Q&A with cited evidence; module explanations | Time-to-correct-answer, with vs without the tool (small user study, §5) |
| "Why was this changed?" — knowledge leaves with people | Commit/PR/issue history retrieval, blame-based line provenance | Expected-source hit rate and citation correctness on history questions |
| Slow bug root-cause analysis | Bug investigation: ranked suspect commits with evidence | Seeded-bug benchmark: introducing commit found in top-1 / top-3 |
| Large PRs are slow to review | PR-Agent review + PR history retrieval | Example PRs with review comments |
| Docs go stale | Knowledge base updated automatically on push/PR via webhooks + Actions | Webhook → searchable latency; update success rate |
| Low test coverage | Qodo Cover test generation in a sandbox with human review | Tests generated / passing / coverage delta |
| Private code can't go to random SaaS | Self-hostable on Podman; local LLM option; login; signed webhooks | Security checks in CI; deployment on our own server |

**Simple ROI model for the presentation.** Fill it with *measured* minutes saved; the inputs below are placeholders:
`monthly value = developers × questions/dev/day × minutes saved/question × working days × loaded cost per minute − (server + LLM API cost)`.

## 3. Competitor comparison

Vendor-reported pricing, as published on the cited pages (checked Nov 2026). Several figures come from comparison blogs written by competitors, so present them as "reported".

| Product | What it does | Reported price | Source |
|---|---|---|---|
| GitHub Copilot | AI assistant in the IDE; chat; code review | Pro $10/mo, Pro+ $39/mo; Business/Enterprise via sales | [Unblocked comparison](https://getunblocked.com/blog/sourcegraph-alternatives/) |
| Cursor | AI editor with codebase index | Teams from $30/user/mo | same |
| Claude Code | Agentic coding in the terminal or IDE | Pro $20/mo; Team $20/seat/mo (annual) | same |
| Sourcegraph (Cody) | Enterprise code search + AI. Free and Pro tiers dropped in 2025; **Cody end-of-life reported for 31 Jan 2027** | Enterprise from ~$16K/yr | [Unblocked](https://getunblocked.com/blog/sourcegraph-alternatives/), [SSOJet](https://ssojet.com/blog/ai-codebase-understanding-tools) |
| Unblocked | Answers "why" questions from code + PRs + Slack + Jira + docs; no symbol-level code search | $29/user/mo (annual) | [Unblocked](https://getunblocked.com/blog/sourcegraph-alternatives/) |
| Greptile | Code-graph Q&A API and PR review | $30/seat/mo | [SSOJet](https://ssojet.com/blog/ai-codebase-understanding-tools) |
| DeepWiki (Cognition/Devin) | Auto-generated repository wiki with diagrams | Free for public repos; private needs Devin | same |
| Qodo | AI code review and test generation | Commercial tiers | [qodo.ai](https://www.qodo.ai/solutions/testing) |
| Aider | Open-source terminal pair programmer (tree-sitter repo map) | Free (Apache-2.0) | [SSOJet](https://ssojet.com/blog/ai-codebase-understanding-tools) |

### Where this project fits (positioning — keep it honest)
- **Not trying to beat Copilot or Cursor at code completion.** Those write code; we explain code and its history with evidence.
- **Closest commercial analogues are Unblocked and Greptile.** Our differentiators to demonstrate:
  1. **Combines code structure (function/class-level parsing with line ranges) with history (commits, diffs, PRs, issues).** Unblocked reports no symbol-level code search.
  2. **Shows its evidence:** every claim carries a citation and a verifier pass; uncertainty is shown when evidence is weak. This targets the 29% trust problem.
  3. **Self-hosted on Podman, with a local-LLM option:** source code never has to leave the company network.
  4. **Bug investigation with ranked suspect commits** plus test recommendations, in one workflow.
  5. **Knowledge base kept current by webhooks/Actions**, with measured freshness.
  6. **Open, inspectable evaluation:** retrieval and latency numbers published with raw data.
- **Limitations to state openly:** a student-scale deployment, fewer integrations (no Slack/Jira yet), smaller evaluation sets, and no enterprise SSO yet.

**Feature-matrix slide:** rows = evidence citations · commit/PR/issue history · symbol-level code search · bug investigation · test generation · self-hostable · local LLM · auto KB updates · mobile app · price. Columns = this project, Copilot, Cursor, Sourcegraph, Unblocked, Greptile, DeepWiki. Fill each cell only from the vendor's docs, with the date checked.

## 4. "What tools are companies using?" — our stack mapped to industry practice

| Layer | Our choice | Industry relevance |
|---|---|---|
| Containers | **Podman** + Podman Compose (rootless, daemonless, OCI) | Same OCI images run on Kubernetes/OpenShift; rootless containers are a security best practice |
| CI/CD | **GitHub Actions** + GHCR + a deploy job with manual approval | The standard CI for GitHub-hosted code |
| API | FastAPI + Pydantic (OpenAPI docs auto-generated) | Common Python API stack |
| RAG / LLM orchestration | **LangChain** + **LangGraph** | The most widely used open LLM application framework |
| Retrieval | ChromaDB (vectors) + BM25S (keywords) + RRF | Hybrid search is the standard production RAG pattern |
| Cache | Redis | Industry-default cache |
| Models | Hosted LLM API + local Ollama option | The cost/latency/privacy trade-off companies actually make |
| Security in CI | gitleaks, pip-audit, Trivy; HMAC-signed webhooks | Standard supply-chain checks |
| AI in the SDLC | Qodo (tests, PR review), an AI agent for issue→draft-PR | How teams add AI into pipelines with humans in the loop |
| Mobile | Kotlin + Jetpack Compose | Google's recommended Android toolkit |

## 5. How to *prove* value (evaluation, not claims)
1. **Retrieval quality:** expected-source hit rate, Recall@K and MRR on ~60 verified questions; compare no-RAG vs v1 vs v2.
2. **Answer trust:** citation correctness and faithfulness (verifier plus a human spot-check).
3. **Latency:** P50/P95/P99 per stage, compared with the v1 numbers (37.11 s average RAG answer).
4. **Small task study** (5–8 classmates, as the ethics rules allow): the same 6 tasks on an unfamiliar repo, half with the tool and half with GitHub search only. Measure time and correctness. Report it as a pilot study with its limitations.
5. **Bug check:** a few deliberately introduced bugs in a test repo with known commits; report whether the tool ranks the right commit in its top 3.
6. **Automation:** push → searchable time; duplicate-webhook rejection rate.
