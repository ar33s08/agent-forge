# NVIDIA Contact Conversation Prep

## Goal
Build a professional relationship with the NVIDIA contact (via Pico PM referral). The conversation should feel like a technical peer exchange, not a job request.

## Your 60-Second Introduction

"I'm Arees Manesia. I just shipped AgentForge, an open-source agent runtime that adds validated tool dispatch, execution budgets, and eval-as-CI to LLM agents. I built it on my own hardware — a MacBook for orchestration and an NVIDIA DGX Spark for inference. I've been running real agent workloads against Qwen 35B on the Spark and measuring latency, token usage, and failure modes. I'm reaching out because I'd love your perspective on how agent observability fits into NVIDIA's stack, and I'd value your advice on where someone with my background might fit at NVIDIA."

## Your 2-Minute Project Walkthrough

"AgentForge is a library, an HTTP service, and a CLI that all drive the same agent engine. The core insight is that most agent code stops at 'the model called a tool, cool.' Production agents need answers to questions demos never ask: what happened when the model passed bad arguments, what did the run cost, did it loop, did a deploy change behavior?

The runtime validates tool arguments against pydantic models before execution, isolates tool crashes so they become observations the model can recover from, and enforces budgets on both steps and dollars. Every step is persisted to sqlite with tokens and cost. The eval harness runs 12 golden tasks and fails CI if behavior regresses.

I tested it against Qwen 35B on my DGX Spark. A single agent run takes 5 to 17 seconds end to end, uses 700 to 1100 tokens, and makes 1 to 3 tool calls. The trace tells you exactly what happened at each step.

What excites me about this for NVIDIA is the distributed inference angle — tasks originating on a MacBook, inference running on Spark infrastructure, with full observability into the agent's behavior."

## Architecture Explanation

"The system has three layers:

1. **Provider layer**: OpenAI-compatible HTTP provider. Works with any endpoint that speaks the OpenAI protocol — OpenAI, vLLM, Ollama, Azure gateways.

2. **Agent loop**: The core runtime. Takes a goal, calls the LLM, parses tool calls, validates arguments, executes tools, feeds results back as observations, and repeats until done or budget exhausted.

3. **Persistence layer**: RunStore writes every step to sqlite — LLM calls, tool calls, latencies, tokens, cost. The HTTP service exposes this via REST APIs.

The CLI, library, and HTTP service all use the same engine. One mental model, three front doors."

## Questions He Might Ask

1. "Why did you choose AgentForge over ContextFloor or GGUF Sentinel?"
   - Answer: AgentForge was the only candidate with a complete product stack — library, service, CLI, Docker, evals. It solves the largest problem (agent reliability) and has the fastest path to real users.

2. "What's the hardest technical problem you solved?"
   - Answer: Tool crash isolation. The agent process must never die because a tool had a bad afternoon. Every tool call returns a ToolResult(ok=True/False) that gets fed back to the model as an observation. The model can recover from failures instead of the whole system collapsing.

3. "How do you evaluate agent behavior?"
   - Answer: Eval-as-CI. I have a golden task pack of 12 deterministic scenarios. The harness runs each task through a fresh agent with a MockProvider and grades on pass rate, tool selection accuracy, and budget compliance. CI fails if any threshold slips.

4. "What's next for AgentForge?"
   - Answer: External tester recruitment, landing page launch, and community feedback. I want real users running real agents, not just my own tests.

## Questions You Should Ask Him

1. "How does NVIDIA think about agent observability in their stack? Is there a vision for tools that help developers debug agent behavior at scale?"

2. "What would make someone with your PM background successful at NVIDIA?"

3. "What's the biggest misconception people have about working at NVIDIA?"

4. "If you were hiring for a team building agent infrastructure, what would you look for in a candidate?"

5. "How do you see the DGX Spark fitting into NVIDIA's strategy for edge inference?"

## Conversation Outline

1. **Introduce yourself** (60 sec): Background, what you built, why you're reaching out
2. **Walk through AgentForge** (2 min): Problem, solution, real numbers
3. **Ask about NVIDIA's vision** (open): Agent observability, DGX Spark strategy
4. **Share your learning journey** (authentic): What you've discovered building this
5. **Ask for advice** (humbling): Where someone with your background might fit
6. **Follow up** (professional): Offer to share the code, ask for feedback

## Follow-Up Message (after conversation)

"Thanks for the conversation today — I really appreciated your perspective on [specific topic]. I've attached the AgentForge repo if you want to take a look. If there's anywhere at NVIDIA that might fit my background, I'd love to hear about it. Happy to share the codebase details or the benchmark data if that's useful."

## Key Principles

- **Don't make it a job request.** Make it a peer exchange. You're sharing what you built and asking for their perspective.
- **Be specific with numbers.** Real agent runs, real latency, real token counts. Not hypothetical.
- **Acknowledge limitations.** "The sqlite store is single-worker" is honest. "No web dashboard yet" is honest. Honesty builds trust.
- **Ask genuine questions.** You're there to learn, not to pitch.
- **Follow up professionally.** Within 48 hours, reference something specific from the conversation.

## What NOT to Do

- Don't oversell yourself. Let the work speak.
- Don't badmouth existing tools. Critique the problem space, not the competitors.
- Don't ask for a job directly. Ask for advice first.
- Don't fabricate numbers or experiences. Everything you say should be verifiable.
