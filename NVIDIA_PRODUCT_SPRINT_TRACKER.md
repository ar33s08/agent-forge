# NVIDIA_PRODUCT_SPRINT_TRACKER.md

## Master Plan: AgentForge → Real Product Launch → NVIDIA Portfolio

| # | Task | Owner | Priority | Status | Dependency | Deliverable | Verification |
|---|------|-------|----------|--------|------------|-------------|--------------|
| 1 | Audit all 5 repos + score | Hermes | P0 | ✅ DONE | — | PRODUCT_SELECTION_REPORT.md | Evidence-based scoring table |
| 2 | Select product + define target customer | Hermes | P0 | ✅ DONE | #1 | AgentForge selected | User hypothesis confirmed by audit |
| 3 | Wire live-provider CLI (openai/compatible) | Hermes | P0 | ✅ DONE | #2 | cli.py + tests | 34 tests pass, eval 12/12, CI green |
| 4 | Create sprint tracker | Hermes | P0 | ✅ DONE | — | This file | — |
| 5 | Write MVP requirements (PRODUCT_REQUIREMENTS.md) | Hermes | P1 | 🔲 TODO | #3 | Requirements doc | User stories + acceptance criteria |
| 6 | Write product strategy (PRODUCT_STRATEGY.md) | Hermes | P1 | 🔲 TODO | #5 | Strategy doc | Positioning + roadmap |
| 7 | Quick-start documentation | Hermes | P1 | 🔲 TODO | #3 | README update + docs/ | Fresh-clone install proof |
| 8 | Landing page draft | Hermes | P2 | 🔲 TODO | #6 | index.html | Professional technical design |
| 9 | Product case study | Hermes | P2 | 🔲 TODO | #7, #8 | PRODUCT_CASE_STUDY.md | Real metrics + decisions |
| 10 | Benchmark report (MacBook→Spark) | Hermes | P2 | 🔲 TODO | #9 | BENCHMARK.md | Actual measurements, no fabrication |
| 11 | Resume + LinkedIn updates | Hermes | P2 | 🔲 TODO | #9 | Updated resume | Positioning as Technical Project Coordinator |
| 12 | NVIDIA contact conversation prep | Hermes | P2 | 🔲 TODO | #9, #11 | Conversation guide | 60-sec intro + 2-min walkthrough |
| 13 | Technical flash course | Hermes | P3 | 🔲 TODO | #12 | Course modules | Explain system without Qwen |
| 14 | Public release (v0.2.0 tag + GitHub release) | Arees | P1 | 🔲 TODO | #3, #7 | GitHub release | Versioned release with notes |
| 15 | Launch announcement | Arees | P1 | 🔲 TODO | #8, #14 | HN/Reddit/LinkedIn post | Real distribution, no spam |
| 16 | External tester recruitment | Arees | P2 | 🔲 TODO | #14 | 5+ external testers | Actual feedback, no fabrication |

## Blockers

| Blocker | Impact | Workaround |
|---------|--------|------------|
| Spark SSH denied (publickey) | Can't run live Qwen demo tonight | Use mock provider for demos; Spark demo deferred until SSH fixed |
| No PyPI account yet | Can't publish `pip install agent-forge` | Prepare everything; Arees creates account when ready |
| No external testers yet | Can't validate with real users | Recruit after public release (Day 3) |

## Tonight's Completed Work

- [x] Audited agent-forge, contextfloor, gguf-sentinel, ediscovery-copilot, aws-cloud-ops
- [x] Scored all candidates (AgentForge wins: complete stack, largest market, free PyPI name)
- [x] Wired live-provider CLI path (openai/any OpenAI-compatible endpoint)
- [x] Added 8 new tests for CLI provider wiring (34 total, all green)
- [x] Verified: pytest, eval gate (12/12), ruff, gate.py
- [x] Committed and pushed to main (3395812)
- [x] Created sprint tracker

## Tomorrow's Execution List (Day 2)

1. Write PRODUCT_REQUIREMENTS.md (user stories, MVP scope, acceptance criteria)
2. Write PRODUCT_STRATEGY.md (positioning, differentiation, roadmap)
3. Update README with live-provider examples + quick-start
4. Fresh-clone install proof (stranger test)
5. Draft landing page
6. Create initial PRODUCT_CASE_STUDY.md

## Day 3 — Public Release

1. Bump version to 0.2.0
2. Create GitHub release with notes
3. Publish landing page
4. Record demo video
5. Write technical launch article
6. Announce on HN/Reddit/LinkedIn
7. Begin external tester recruitment
