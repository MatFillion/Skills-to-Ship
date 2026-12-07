# Node and edge definitions for the skill-chaining explorer.
# Paths are relative to src/ (cloned by setup.sh).

P = "cursor_plugins/pstack/"  # pstack is a folder of Cursor's plugins repo; REPOS["pstack"]["subdir"] carries that into links
M = "mattpocock_skills/"
A = "addyosmani_agent-skills/"

REPOS = {
    "pstack": {"name": "pstack", "author": "Lauren Tan (poteto)", "repo": "cursor/plugins", "subdir": "pstack/", "prefix": P,
               "model": "One router skill",
               "summary": "You type /poteto-mode once. It picks a playbook; the playbook's steps and poteto-mode's standing triggers name the skills to read, so the chain runs on its own until a ready PR is open. Almost every skill sets disable-model-invocation: true, so nothing loads unless a loaded file points at it."},
    "pocock": {"name": "mattpocock-skills", "author": "Matt Pocock", "repo": "mattpocock/skills", "prefix": M,
               "model": "Handoffs through files and the tracker",
               "summary": "You type a command at each phase. Each one leaves an artifact (glossary, ADRs, spec, tickets, commits) for the steps after it; grilling, spec and tickets also share one context window. Inside a phase, skills call each other explicitly with \"Call the Skill tool with …\"."},
    "osmani": {"name": "agent-skills", "author": "Addy Osmani", "repo": "addyosmani/agent-skills", "prefix": A,
               "model": "One command per phase",
               "summary": "Most slash commands open with \"Invoke the X skill\" and add a short checklist. You move the work from phase to phase. Helper skills load from their descriptions, and /ship is the only command that fans out to several subagents in parallel."},
}

# trigger: manual | chained | model | sub | outcome | hook
NODES = {}

def node(id, author, title, trigger, how, chains="", files=(), sub=None, note="", hook=""):
    NODES[id] = dict(id=id, author=author, title=title, trigger=trigger, how=how,
                     chains=chains, files=list(files), note=note, hook=hook)

# ---------------- pstack ----------------
node("p_mode", "pstack", "/poteto-mode", "manual",
     "You type it with the intent: “/poteto-mode let customers pay an invoice online by card”. Its frontmatter sets disable-model-invocation: true, so the agent never loads it on its own.",
     "Restates the goal, then matches the task to a playbook and copies that playbook's steps into the todo list. Its Non-negotiables also wire standing triggers: prose → unslop, PR descriptions → technical-writing, before commit → deslop, before review → no-comments, long or unattended work → show-me-your-work.",
     [P+"skills/poteto-mode/SKILL.md", P+"skills/poteto-mode/worker.md"])
node("p_feature", "pstack", "Feature playbook", "chained",
     "Chosen by /poteto-mode from its Playbooks list (“Match the task to a playbook and open its steps at playbooks/<title>.md”). A playbook is a reference file inside poteto-mode, not a skill.",
     "Eight numbered steps: trace the subsystem → architect → throughput checkpoint (four todo items) → delegated implementation (or arena) → verify on the matching surface → small ordered commits → interrogate if contested → Opening a PR. It ends with a Reply contract.",
     [P+"skills/poteto-mode/playbooks/feature.md"])
node("p_how", "pstack", "Trace the subsystem", "chained",
     "Feature step 1: “Trace the affected subsystem.” The step names no skill. pstack ships a /how skill for this, but its model invocation is disabled and the playbook doesn't point to it, so it only runs if you type it.",
     "The agent reads the invoices and billing code itself, then the playbook moves on to architect.",
     [P+"skills/how/SKILL.md"], note="The file shown is the /how skill, for reference. The current Feature playbook does not call it.")
node("p_arch", "pstack", "/architect", "chained",
     "Feature step 2: “`architect` for the shape.” Also a standing trigger in poteto-mode: “Across a function boundary → architect”.",
     "Sketches two shapes and picks one. For a large or contested design it hands off to arena (parallel runners).",
     [P+"skills/architect/SKILL.md"])
node("p_checkpoint", "pstack", "Throughput checkpoint", "chained",
     "Feature step 3: “Write the throughput checkpoint as four todo items.” No skill is named; the playbook spells it out.",
     "Four todo items: blocking first steps, independent workstreams, shared mutable state, smallest safe decomposition. A dimension that does not apply stays as “n/a: <reason>”.",
     [P+"skills/poteto-mode/playbooks/feature.md"])
node("p_impl", "pstack", "Implement (delegated)", "chained",
     "Feature step 4: “Delegate code-writing to a subagent …” with file paths, the data shape (per principle-model-the-domain) and success criteria. It is mandatory: “no skip-with-reason escape”.",
     "Spawns a poteto-agent (single owner), or arena runners plus a cross-judge when several shapes are valid. The parent reviews the diff itself.",
     [P+"skills/principle-model-the-domain/SKILL.md", P+"skills/arena/SKILL.md"])
node("p_verify", "pstack", "Verify + ordered commits", "chained",
     "Feature steps 5–6. The playbook names principle-sequence-verifiable-units; poteto-mode's Principles index adds prove-it-works before declaring done.",
     "Each unit is built, verified and committed before the next. Then interrogate if the design is contested, else Opening a PR.",
     [P+"skills/principle-prove-it-works/SKILL.md", P+"skills/principle-sequence-verifiable-units/SKILL.md"])
node("p_interrogate", "pstack", "/interrogate", "chained",
     "Feature step 7, only “if the design is contested”. Also a poteto-mode trigger: “Contested design → interrogate”.",
     "Runs arena's fan-out with adversary subagents. Only findings proven by a run survive; it reports, it doesn't fix.",
     [P+"skills/interrogate/SKILL.md"])
node("p_smyw", "pstack", "/show-me-your-work", "chained",
     "Runs alongside, not as a step. poteto-mode: “Long or unattended work → show-me-your-work”. You can also type it.",
     "Appends one TSV row per decision (ts, phase, decision, why, evidence, result). Before handoff the agent audits the log against its transcript, then a model from another vendor reads the trail and flags what needs your attention; the reply ends with an Attention section.",
     [P+"skills/show-me-your-work/SKILL.md"])
node("p_openpr", "pstack", "Opening a PR playbook", "chained",
     "Feature step 8: “Run Opening a PR.” Every code playbook ends here, so no command is needed.",
     "Work in a worktree off trunk, rebase into small landable commits, run /deslop before commit, then open the PR ready (not draft). no-comments, technical-writing and unslop join through poteto-mode's standing triggers. It does not start a babysit.",
     [P+"skills/poteto-mode/playbooks/opening-a-pr.md"])
node("p_deslop", "pstack", "/deslop", "chained",
     "Named by Opening a PR (“Run /deslop from cursor-team-kit over the diff before commit”) and by poteto-mode. It ships in the cursor-team-kit plugin, not in pstack.",
     "Checks the diff against main and removes AI-generated slop introduced in the branch. pstack names no fallback: its README says to install cursor-team-kit alongside pstack for the full set.",
     [], note="Not in pstack: /deslop comes from cursor-team-kit, the plugin next to pstack in the same cursor/plugins repository.")
node("p_nocomments", "pstack", "/no-comments", "chained",
     "A standing trigger in poteto-mode's Non-negotiables: “Before review → no-comments”. No playbook step calls it; Opening a PR names only /deslop. It is shown here because review is next. The Autopilot playbook gives the order: the slop-strip, then the /no-comments pass.",
     "Spawns the Comment Sicko subagent, fixes accepted findings, and offers encodings (lint, type, test) for constraints a comment claimed.",
     [P+"skills/no-comments/SKILL.md"])
node("p_writing", "pstack", "/technical-writing + /unslop", "chained",
     "Standing triggers in poteto-mode: “Prose, your reply included → unslop. Docs, PR descriptions, commit messages → technical-writing.” They apply to every commit message and reply in the run, not only to the PR.",
     "Produces the title (type(scope): subject) and the briefing-style body.",
     [P+"skills/technical-writing/SKILL.md", P+"skills/unslop/SKILL.md"])
node("p_pr", "pstack", "PR opened", "outcome",
     "End of Opening a PR.",
     "A one-minute briefing under 40 lines, empty headings dropped: Why · What changed · Scope · Tradeoffs (only rejected alternatives a reviewer would ask about) · Blast Radius · Verification. Evidence logs go in a linked file or comment (worker.md).",
     [P+"skills/poteto-mode/playbooks/opening-a-pr.md", P+"skills/poteto-mode/worker.md"])
node("p_babysit", "pstack", "Babysit playbook", "manual",
     "You ask for PR status; poteto-mode routes it (“PR status → the Babysit playbook”). Opening a PR states: “Opening a PR does not start a babysit.”",
     "Declares a mode (drive, threads-only, check), then takes blockers in order: conflicts, threads, CI. A conflict is reported, not resolved: it never rebases or force-pushes. Never merges.",
     [P+"skills/poteto-mode/playbooks/babysit.md"])
node("p_ship", "pstack", "Shipping playbook", "manual",
     "You ask to land; poteto-mode routes it (“Landing a green stack → the Shipping playbook”).",
     "One independent verifier per PR posts PASS, PASS+NOTES or FAIL; only the contiguous verified run lands, bottom-up.",
     [P+"skills/poteto-mode/playbooks/shipping.md"])
node("p_reflect", "pstack", "/reflect", "manual",
     "You type it (“Use when the user says reflect”). Model invocation is disabled.",
     "Mines the transcript and routes each durable lesson to an edit on an existing skill.",
     [P+"skills/reflect/SKILL.md"])
# pstack subagents
node("ps_arena_design", "pstack", "arena runners (large designs)", "sub",
     "architect: “For a large or contested design, run the arena skill instead of sketching alone.”",
     "Runners build competing shapes; the parent picks a base and grafts the best parts.",
     [P+"skills/arena/SKILL.md"])
node("ps_agent", "pstack", "poteto-agent (single owner)", "sub",
     "Feature step 4 delegates code-writing. poteto-mode: “Use subagent_type: poteto-agent for any subagent you spawn directly inside a playbook step.”",
     "Reads poteto-mode in full, then worker.md rules apply. Returns a diff the parent reviews.",
     [P+"agents/poteto-agent.md", P+"skills/poteto-mode/worker.md"])
node("ps_arena_impl", "pstack", "/arena runners ×N + cross-judge", "sub",
     "Feature step 4, when the implementation has multiple valid shapes.",
     "N candidates in parallel. A cross-judge from another vendor scores them and recommends a base; the parent picks, then grafts in the strongest parts of the losers.",
     [P+"skills/arena/SKILL.md"])
node("ps_adversaries", "pstack", "Adversary panel (multi-model)", "sub",
     "interrogate's Fan out section spawns each adversary as a generalPurpose subagent, one per model in the review panel.",
     "Each adversary must prove a finding with a run; the parent reruns each command to verify.",
     [P+"skills/interrogate/SKILL.md"])
node("ps_sicko", "pstack", "Comment Sicko", "sub",
     "Spawned by no-comments.",
     "Deletes the comments that fail its keep list and flags code to reshape; it never writes application code. The parent checks its report and diff, then fixes accepted findings.",
     [P+"agents/comment-sicko.md"])
node("ps_verifier", "pstack", "Verifier per PR", "sub",
     "Shipping step 1: “One verifier per PR … Only a verdict from an agent that did not write the code counts.”",
     "Runs the change as a user would and posts PASS, PASS+NOTES or FAIL on the PR.",
     [P+"skills/poteto-mode/playbooks/shipping.md"])

# ---------------- Pocock ----------------
node("m_grill", "pocock", "/grill-with-docs", "manual",
     "You type it with the intent. disable-model-invocation: true.",
     "Its whole body is one line: “Call the Skill tool twice, for grilling and domain-modeling.”",
     [M+"skills/engineering/grill-with-docs/SKILL.md"])
node("m_grilling", "pocock", "grilling", "chained",
     "Called by grill-with-docs. It has no disable flag, so the agent can also load it from its description when you say “grill me”.",
     "Works the design tree in rounds: each round asks every question whose prerequisites are settled, numbered and with a recommended answer, then waits for yours.",
     [M+"skills/productivity/grilling/SKILL.md"])
node("m_domain", "pocock", "domain-modeling", "chained",
     "Called by grill-with-docs. Also model-invocable: “Use when discussing codebase terminology, writing or editing a GLOSSARY.md, or recording or editing an ADR.”",
     "Updates GLOSSARY.md inline and offers an ADR only when the decision is hard to reverse, surprising without context, and the result of a real trade-off.",
     [M+"skills/engineering/domain-modeling/SKILL.md", M+"skills/engineering/domain-modeling/ADR-FORMAT.md", M+"skills/engineering/domain-modeling/GLOSSARY-FORMAT.md"])
node("m_spec", "pocock", "/to-spec", "manual",
     "You type it after grilling, when the build will span several sessions; ask-matt sends a single-session change straight to /implement. disable-model-invocation: true.",
     "Synthesizes the conversation into a spec and publishes it to the configured tracker: GitHub or GitLab issues, or local markdown files under .scratch/. No new interview, but it confirms the test seams with you first.",
     [M+"skills/engineering/to-spec/SKILL.md"])
node("m_tickets", "pocock", "/to-tickets", "manual",
     "You type it. disable-model-invocation: true.",
     "Tracer-bullet tickets, each declaring its blocking edges, published to the configured tracker once you approve the breakdown.",
     [M+"skills/engineering/to-tickets/SKILL.md"])
node("m_impl", "pocock", "/implement #ticket", "manual",
     "You type it, usually with a ticket reference. disable-model-invocation: true.",
     "“Call the Skill tool with tdd where possible” → “Once done, commit your work” → “Then call the Skill tool with code-review … Commit any fixes on top.”",
     [M+"skills/engineering/implement/SKILL.md"])
node("m_implspec", "pocock", "/implement-spec (alternative)", "manual",
     "You type it instead of /implement to build the whole spec at once.",
     "Runs the ticket graph's frontier with implementer subagents (each calls tdd) on one integration branch, then calls code-review on that branch. Where the tracker closes work through PRs, it opens a draft PR after the first merge and marks it ready after the review.",
     [M+"skills/engineering/implement-spec/SKILL.md"])
node("m_tdd", "pocock", "tdd", "chained",
     "Called by /implement (and by each implementer subagent). Also model-invocable from its description.",
     "The red → green loop, one vertical slice at a time. Refactoring is not part of the loop: it belongs to code-review.",
     [M+"skills/engineering/tdd/SKILL.md", M+"skills/engineering/tdd/tests.md", M+"skills/engineering/tdd/mocking.md"])
node("m_commit", "pocock", "Commit", "outcome",
     "/implement: “Once done, commit your work to the current branch.”",
     "The commit comes before the review; review fixes are committed on top.",
     [M+"skills/engineering/implement/SKILL.md"])
node("m_review", "pocock", "code-review", "chained",
     "Called by /implement after the commit (“Then call the Skill tool with code-review”). Also model-invocable.",
     "Two parallel sub-agents, Standards and Spec, then aggregated side by side. Fixes get committed on top.",
     [M+"skills/engineering/code-review/SKILL.md"])
node("m_pr", "pocock", "pr", "model",
     "No disable flag; description is just “Use when writing a PR body.” It loads when you or a skill ask for a PR.",
     "Summary as the smallest visual, Evidence (before/after), Merge Danger (one-way vs two-way door, blast radius).",
     [M+"skills/engineering/pr/SKILL.md"])
node("m_handoff", "pocock", "/handoff (optional)", "manual",
     "You type it at a phase boundary, only if the work travels (new harness, repo, colleague, or a side task). See ask-matt's phase-boundary tree.",
     "Writes a portable markdown file for another agent.",
     [M+"skills/productivity/handoff/SKILL.md", M+"skills/engineering/ask-matt/PHASE-BOUNDARIES.md"])
node("m_retro", "pocock", "/retro", "manual",
     "You type it after the session. disable-model-invocation: true.",
     "Suggests improvements to the agent's environment, most severe first.",
     [M+"skills/engineering/retro/SKILL.md"])
node("ms_impl", "pocock", "Implementer subagents ×N", "sub",
     "implement-spec step 4: “Use a fresh implementer subagent for each ticket, each in its own worktree on its own branch.” A merger subagent folds each into the integration branch.",
     "Each calls tdd, merges the integration tip, reports done; new frontier tickets start more implementers.",
     [M+"skills/engineering/implement-spec/SKILL.md"])
node("ms_std", "pocock", "Standards sub-agent", "sub",
     "code-review step 4: “Issue both sub-agent calls together, in the foreground, and aggregate the reports they return.”",
     "Does the code follow this repo's documented standards? It also carries a fixed baseline of Fowler code smells that applies even when the repo documents nothing.",
     [M+"skills/engineering/code-review/SKILL.md"])
node("ms_spec", "pocock", "Spec sub-agent", "sub",
     "Spawned in parallel with Standards. Skipped if no spec exists.",
     "Does the code match what the issue or spec asked for?",
     [M+"skills/engineering/code-review/SKILL.md"])

# ---------------- Osmani ----------------
node("a_meta", "osmani", "using-agent-skills", "model",
     "Description: “Use when starting a session …”. A session-start hook exists, but it is not wired on Claude Code or Codex, which route skills from descriptions natively.",
     "Maps the task to the right skill and sets shared operating rules.",
     [A+"skills/using-agent-skills/SKILL.md", A+"hooks/session-start.sh"])
node("a_spec", "osmani", "/spec", "manual",
     "You type it with the intent. The command file says “Invoke the agent-skills:spec-driven-development skill.”",
     "Asks clarifying questions, writes SPEC.md (or a delta spec), and confirms with you before going further.",
     [A+".claude/commands/spec.md", A+"skills/spec-driven-development/SKILL.md"])
node("a_interview", "osmani", "interview-me", "model",
     "Loads from its description when the ask is underspecified (“build me X” without “for whom” or “why now”). The source places it before the spec: “before any plan, spec, or code exists”.",
     "One question at a time until ~95% confident about the intent. It restates the intent, offers the spec as a next step and stops its turn; you choose.",
     [A+"skills/interview-me/SKILL.md"])
node("a_plan", "osmani", "/plan", "manual",
     "You type it. The command invokes planning-and-task-breakdown.",
     "Writes tasks/plan.md and tasks/todo.md with vertical slices and acceptance criteria, then waits for your review.",
     [A+".claude/commands/plan.md", A+"skills/planning-and-task-breakdown/SKILL.md"])
node("a_build", "osmani", "/build", "manual",
     "You type it per task, or /build auto for the whole plan after one approval. The command invokes incremental-implementation alongside test-driven-development.",
     "RED → GREEN → full suite → build → commit → mark task complete. Stops on blockers, high-risk changes or ambiguity.",
     [A+".claude/commands/build.md", A+"skills/incremental-implementation/SKILL.md"])
node("a_tdd", "osmani", "test-driven-development", "chained",
     "Invoked by /build and by /test. Also model-invocable when implementing any logic.",
     "Red-green-refactor; Prove-It pattern for bugs.",
     [A+"skills/test-driven-development/SKILL.md"])
node("a_test", "osmani", "/test", "manual",
     "You type it. It is the Verify phase in the README's lifecycle, between /build and /review. The command invokes test-driven-development.",
     "New features: failing tests first, then the code, then refactor with tests green. Bugs: the Prove-It pattern, a test that reproduces the bug before the fix. Browser issues also invoke browser-testing-with-devtools.",
     [A+".claude/commands/test.md", A+"skills/test-driven-development/SKILL.md"])
node("a_helpers", "osmani", "Build helpers", "model",
     "Load from their descriptions as the task calls for them: designing an API, building UI, setting up context.",
     "api-and-interface-design · frontend-ui-engineering · context-engineering.",
     [A+"skills/api-and-interface-design/SKILL.md", A+"skills/frontend-ui-engineering/SKILL.md", A+"skills/context-engineering/SKILL.md"])
node("a_review", "osmani", "/review", "manual",
     "You type it; installed as a Claude Code plugin it is /agent-skills:review, because /review is a built-in. The command invokes code-review-and-quality and points to security-and-hardening and performance-optimization for two of its axes.",
     "Five axes; findings labelled Critical / Required / Optional / Nit with file:line.",
     [A+".claude/commands/review.md", A+"skills/code-review-and-quality/SKILL.md"])
node("a_simplify", "osmani", "/code-simplify (optional)", "manual",
     "You type it if the code works but reads poorly.",
     "Behaviour-preserving simplification, tests after each change, then code-review-and-quality.",
     [A+".claude/commands/code-simplify.md", A+"skills/code-simplification/SKILL.md"])
node("a_git", "osmani", "git-workflow-and-versioning", "model",
     "Description: “Use when making any code change … committing, branching … opening or reviewing a pull request …”",
     "Atomic commits, ~100-line changes, descriptive messages, change summaries, changelog.",
     [A+"skills/git-workflow-and-versioning/SKILL.md"])
node("a_adr", "osmani", "documentation-and-adrs", "model",
     "Description: “Use when you need to document an architecture decision (ADR) … shipping features …”. /ship's merge phase also checks that ADRs exist.",
     "ADR template (Context, Decision, Alternatives Considered, Consequences), changelog, keep CLAUDE.md current.",
     [A+"skills/documentation-and-adrs/SKILL.md"])
node("a_ship", "osmani", "/ship", "manual",
     "You type it. The command opens with “Invoke the agent-skills:shipping-and-launch skill” and describes itself as a fan-out orchestrator.",
     "Invokes shipping-and-launch, then Phase A spawns three persona subagents itself, in one turn (skipped only for a tiny, low-risk diff). Phase B merges their reports in the main context. Phase C writes the decision and rollback plan.",
     [A+".claude/commands/ship.md"])
node("a_launch", "osmani", "shipping-and-launch", "chained",
     "Invoked by /ship. Also model-invocable when preparing a production deploy.",
     "Pre-launch checklist, feature flags, staged rollout, monitoring, rollback strategy.",
     [A+"skills/shipping-and-launch/SKILL.md"])
node("a_decision", "osmani", "Ship Decision: GO / NO-GO", "outcome",
     "/ship Phase C.",
     "Blockers, recommended fixes, acknowledged risks, rollback plan (triggers, procedure, RTO), full specialist reports.",
     [A+".claude/commands/ship.md"])
node("as_cr", "osmani", "code-reviewer", "sub",
     "/ship Phase A: “Spawn three subagents concurrently using the Agent tool.” The command spawns them, not the shipping-and-launch skill.",
     "Five-axis review of the staged changes or recent commits.",
     [A+"agents/code-reviewer.md"])
node("as_sec", "osmani", "security-auditor", "sub",
     "/ship Phase A.",
     "Vulnerability and threat-model pass: OWASP Top 10, secrets, auth, dependency CVEs.",
     [A+"agents/security-auditor.md"])
node("as_test", "osmani", "test-engineer", "sub",
     "/ship Phase A.",
     "Coverage gaps: happy path, edge cases, error paths, concurrency.",
     [A+"agents/test-engineer.md"])

# Node kind: what the file behind the card is. build.py derives on/off menu for kind "skill" from frontmatter.
KIND = {
    "p_feature": "playbook", "p_openpr": "playbook", "p_babysit": "playbook", "p_ship": "playbook",
    "p_how": "step", "p_checkpoint": "step", "p_impl": "step", "p_verify": "step",
    "p_deslop": "external", "p_writing": "skill",
    "a_spec": "command", "a_plan": "command", "a_build": "command", "a_review": "command",
    "a_simplify": "command", "a_ship": "command", "a_helpers": "skill", "a_test": "command",
}

# Phases shared by all three columns, so a row reads across systems.
PHASES = [
    ("start", "Start", "How the run begins"),
    ("shape", "Shape", "Questions, design, spec"),
    ("plan", "Plan", "Break the work down"),
    ("build", "Build", "Write and test the code"),
    ("review", "Review", "Check the work"),
    ("ship", "Open PR", "Clean up, write, open"),
    ("merge", "Until merge", "PR open: status, verify, land"),
    ("wrapup", "Session wrap-up", "Runs alongside review; doesn't wait for merge"),
]

# Layout: system -> phase -> rows; each row lists node ids left to right. None keeps a slot empty.
COLUMNS = {
    "pstack": {
        "start": [["p_mode"], ["p_feature", "p_smyw"]],
        "shape": [["p_how"], ["p_arch", "ps_arena_design"]],
        "plan": [["p_checkpoint"]],
        "build": [["p_impl"], ["ps_agent", "ps_arena_impl"]],
        "review": [["p_verify"], ["p_interrogate"], ["ps_adversaries"]],
        "ship": [["p_openpr"], ["p_deslop"], ["p_nocomments"], ["ps_sicko"], ["p_writing"], ["p_pr"]],
        "merge": [["p_babysit"], ["p_ship"], ["ps_verifier"]],
        "wrapup": [["p_reflect"]],
    },
    "pocock": {
        "start": [["m_grill"]],
        "shape": [["m_grilling", "m_domain"]],
        "plan": [["m_spec"], ["m_tickets"]],
        "build": [["m_impl", "m_implspec"], [None, "ms_impl"], ["m_tdd"], ["m_commit"]],
        "review": [["m_review"], ["ms_std", "ms_spec"]],
        "ship": [["m_pr"]],
        "merge": [],
        "wrapup": [["m_handoff", "m_retro"]],
    },
    "osmani": {
        "start": [["a_meta"]],
        "shape": [["a_interview"], ["a_spec"]],
        "plan": [["a_plan"]],
        "build": [["a_build"], ["a_tdd", "a_helpers"]],
        "review": [["a_test"], ["a_review"], ["a_simplify"]],
        "ship": [["a_git"], ["a_adr"], ["a_ship", "a_launch"], ["as_cr", "as_sec", "as_test"], ["a_decision"]],
        "merge": [],
        "wrapup": [],
    },
}

# How the next step is reached:
#   you   you type a command or ask for it
#   call  the previous skill, command or playbook calls it (Skill-tool call or a named file; the quote shows which)
#   desc  the agent invokes it on its own, from its description
#   spawn a subagent is started
#   step  the next instruction in the same file
VIA = ("you", "call", "desc", "spawn", "step")

PM = P + "skills/poteto-mode/SKILL.md"
FEAT = P + "skills/poteto-mode/playbooks/feature.md"
OPR = P + "skills/poteto-mode/playbooks/opening-a-pr.md"
MI = M + "skills/engineering/implement/SKILL.md"
MIS = M + "skills/engineering/implement-spec/SKILL.md"
GWD = M + "skills/engineering/grill-with-docs/SKILL.md"
SHIP = A + ".claude/commands/ship.md"

EDGES = []
def edge(f, t, via, label="", cond=False, q=None):
    """q = (file, exact quote). build.py fails if the quote is not in the file."""
    assert via in VIA, via
    EDGES.append(dict(f=f, t=t, via=via, l=label, cond=cond, q=q))

# ---------------- pstack ----------------
edge("p_mode", "p_feature", "call", "routes to a playbook", q=(PM, "Match the task to a playbook and open its steps at `playbooks/<title>.md`"))
edge("p_mode", "p_smyw", "call", "long or unattended work", True, (PM, "Long or unattended work → **show-me-your-work**."))
edge("p_feature", "p_how", "step", "step 1", q=(FEAT, "1. Trace the affected subsystem."))
edge("p_how", "p_arch", "call", "step 2", q=(FEAT, "2. `architect` for the shape."))
edge("p_arch", "ps_arena_design", "spawn", "large or contested design", True, (P + "skills/architect/SKILL.md", "For a large or contested design, run the **arena** skill instead of sketching alone."))
edge("p_arch", "p_checkpoint", "step", "step 3", q=(FEAT, "3. Write the throughput checkpoint as four todo items."))
edge("ps_arena_design", "p_checkpoint", "step", "", True)
edge("p_checkpoint", "p_impl", "step", "step 4", q=(FEAT, "4. Delegate code-writing to a subagent"))
edge("p_impl", "ps_agent", "spawn", "delegates", q=(PM, 'Use `subagent_type: "poteto-agent"` for any subagent you spawn directly inside a playbook step.'))
edge("p_impl", "ps_arena_impl", "spawn", "several valid shapes", True, (FEAT, "When the implementation admits multiple valid shapes"))
edge("ps_agent", "p_verify", "step", "steps 5–6", q=(FEAT, "5. Verify on the matching surface."))
edge("ps_arena_impl", "p_verify", "step", "", True)
edge("p_verify", "p_interrogate", "call", "if contested", True, (FEAT, "7. If the design is contested, `interrogate` before shipping."))
edge("p_interrogate", "ps_adversaries", "spawn", "fan-out", q=(P + "skills/interrogate/SKILL.md", "Spawn each adversary as `generalPurpose`."))
edge("ps_adversaries", "p_openpr", "step", "", True)
edge("p_verify", "p_openpr", "call", "step 8", q=(FEAT, "8. Run **Opening a PR**."))
edge("p_openpr", "p_deslop", "call", "before commit", q=(OPR, "Run `/deslop` from `cursor-team-kit` over the diff before commit."))
edge("p_mode", "p_nocomments", "call", "", q=(PM, "Before review → **no-comments**."))
edge("p_nocomments", "ps_sicko", "spawn", "spawns", q=(P + "skills/no-comments/SKILL.md", 'Spawn `Task` with `subagent_type: "comment-sicko"`.'))
edge("p_mode", "p_writing", "call", "", q=(PM, "Docs, PR descriptions, commit messages → **technical-writing**."))
edge("p_openpr", "p_pr", "step", "opens ready PR", q=(OPR, "Open PRs ready, through the run's PR tool with `draft: false`."))
edge("p_pr", "p_babysit", "you", "you ask for status", q=(PM, "PR status → the **Babysit** playbook"))
edge("p_babysit", "p_ship", "you", "you ask to land", q=(PM, "Landing a green stack → the **Shipping** playbook."))
edge("p_ship", "ps_verifier", "spawn", "one per PR", q=(P + "skills/poteto-mode/playbooks/shipping.md", "One verifier per PR"))
edge("p_pr", "p_reflect", "you", "you type /reflect", q=(P + "skills/reflect/SKILL.md", "Use when the user says reflect."))

# ---------------- Pocock ----------------
edge("m_grill", "m_grilling", "call", "Skill tool", q=(GWD, 'Call the Skill tool twice, for "grilling" and "domain-modeling".'))
edge("m_grill", "m_domain", "call", "Skill tool", q=(GWD, 'Call the Skill tool twice, for "grilling" and "domain-modeling".'))
edge("m_grilling", "m_spec", "you", "you type /to-spec", q=(M + "skills/engineering/to-spec/SKILL.md", "Turn the current conversation into a spec and publish it to the project issue tracker"))
edge("m_domain", "m_spec", "you", "")
edge("m_spec", "m_tickets", "you", "you type /to-tickets", q=(M + "skills/engineering/to-tickets/SKILL.md", "Break a plan, spec, or the current conversation into a set of tracer-bullet tickets"))
edge("m_tickets", "m_impl", "you", "you type /implement", q=(MI, "If the user passes a ticket reference, fetch it from the issue tracker"))
edge("m_tickets", "m_implspec", "you", "or /implement-spec")
edge("m_implspec", "ms_impl", "spawn", "one per ticket", q=(MIS, "Use a fresh **implementer subagent** for each ticket, each in its own worktree on its own branch."))
edge("ms_impl", "m_tdd", "call", "each calls tdd", q=(MIS, "calls the Skill tool with `tdd` to build the ticket"))
edge("m_impl", "m_tdd", "call", "Skill tool", q=(MI, 'Call the Skill tool with "tdd" where possible, at pre-agreed seams.'))
edge("m_tdd", "m_commit", "step", "then commit", q=(MI, "Once done, commit your work to the current branch."))
edge("m_commit", "m_review", "call", "Skill tool", q=(MI, 'Then call the Skill tool with "code-review" to review the work.'))
edge("m_implspec", "m_review", "call", "once, when all tickets are merged", q=(MIS, "call the Skill tool with `code-review` on the integration branch."))
edge("m_review", "ms_std", "spawn", "parallel", q=(M + "skills/engineering/code-review/SKILL.md", "Both axes run as **parallel sub-agents**"))
edge("m_review", "ms_spec", "spawn", "parallel", q=(M + "skills/engineering/code-review/SKILL.md", "Both axes run as **parallel sub-agents**"))
edge("ms_std", "m_pr", "desc", "you ask for a PR body", q=(M + "skills/engineering/pr/SKILL.md", "Use when writing a PR body."))
edge("ms_spec", "m_pr", "desc", "")
edge("m_pr", "m_handoff", "you", "optional: work travels", True, (M + "skills/productivity/handoff/SKILL.md", "Compact the current conversation into a handoff document for another agent to pick up."))
edge("m_pr", "m_retro", "you", "you type /retro", q=(M + "skills/engineering/retro/SKILL.md", "Conduct a retrospective on a coding session."))

# ---------------- Osmani ----------------
edge("a_meta", "a_spec", "you", "you type /spec", q=(A + ".claude/commands/spec.md", "Invoke the agent-skills:spec-driven-development skill."))
edge("a_meta", "a_interview", "desc", "if underspecified", True, (A + "skills/interview-me/SKILL.md", "Use when an ask is underspecified"))
edge("a_interview", "a_spec", "you", "intent confirmed: you choose the spec", True, (A + "skills/interview-me/SKILL.md", "hand off to `spec-driven-development` to write it down."))
edge("a_spec", "a_plan", "you", "you type /plan", q=(A + ".claude/commands/plan.md", "Invoke the agent-skills:planning-and-task-breakdown skill."))
edge("a_plan", "a_build", "you", "you type /build", q=(A + ".claude/commands/build.md", "Invoke the agent-skills:incremental-implementation skill"))
edge("a_build", "a_tdd", "call", "invokes", q=(A + ".claude/commands/build.md", "alongside agent-skills:test-driven-development."))
edge("a_build", "a_helpers", "desc", "as needed", True)
edge("a_tdd", "a_review", "you", "you type /review", q=(A + ".claude/commands/review.md", "Invoke the agent-skills:code-review-and-quality skill."))
edge("a_helpers", "a_review", "you", "")
edge("a_tdd", "a_test", "you", "you type /test", True, (A + ".claude/commands/test.md", "Invoke the agent-skills:test-driven-development skill."))
edge("a_test", "a_review", "you", "you type /review")
edge("a_review", "a_simplify", "you", "optional", True, (A + ".claude/commands/code-simplify.md", "Invoke the agent-skills:code-simplification skill."))
edge("a_review", "a_git", "desc", "when committing / opening a PR", True, (A + "skills/git-workflow-and-versioning/SKILL.md", "Use when committing, branching"))
edge("a_simplify", "a_git", "desc", "", True)
edge("a_git", "a_adr", "desc", "when a decision qualifies", True, (A + "skills/documentation-and-adrs/SKILL.md", "Use when you need to document an architecture decision (ADR)"))
edge("a_adr", "a_ship", "you", "you type /ship")
edge("a_ship", "a_launch", "call", "invokes", q=(SHIP, "Invoke the agent-skills:shipping-and-launch skill."))
for s in ("as_cr", "as_sec", "as_test"):
    edge("a_ship", s, "spawn", "Phase A fan-out", q=(SHIP, "Spawn three subagents concurrently using the Agent tool."))
    edge(s, "a_decision", "step", "Phase B merge", q=(SHIP, "The main agent merges in Phase B."))

# Walk-through: one example run per system, "let customers pay an invoice online by card".
RUNS = {
    "pstack": [
        ("p_mode", "You type “/poteto-mode let customers pay an invoice online by card”. The agent restates the goal and the smallest change that meets it."),
        ("p_feature", "It matches the task to the Feature playbook and copies the eight steps into its todo list."),
        ("p_how", "Step 1: it traces the invoices and billing code itself. The step names no skill."),
        ("p_arch", "Step 2 names architect, so the agent opens architect's SKILL.md as a file and sketches the payment flow: checkout, webhook, paid status."),
        ("p_checkpoint", "Step 3: it writes the throughput checkpoint as four todo items."),
        ("p_impl", "Step 4: it delegates the code to a subagent with file paths, the data shape and success criteria."),
        ("ps_agent", "A poteto-agent writes the diff. The parent reviews it."),
        ("p_verify", "Steps 5–6: it pays a test invoice on the real page with a test card, then rebases into small ordered commits."),
        ("p_openpr", "Step 8: it runs the Opening a PR playbook. No command is needed."),
        ("p_deslop", "Before commit: /deslop, from the cursor-team-kit plugin, runs over the diff."),
        ("p_nocomments", "Before review: no-comments spawns Comment Sicko."),
        ("ps_sicko", "Comment Sicko deletes comments and flags code to reshape; the parent checks its diff and fixes the accepted findings."),
        ("p_writing", "technical-writing and unslop shape the title and body."),
        ("p_pr", "The PR opens ready, not draft. The chain stops here."),
        ("p_babysit", "Later, you ask for PR status and the Babysit playbook takes over."),
    ],
    "pocock": [
        ("m_grill", "You type “/grill-with-docs pay invoices by card”. Its body is one line that calls two skills."),
        ("m_grilling", "grilling asks in rounds: every question it can ask now, each with a recommended answer, until the design tree is settled."),
        ("m_domain", "domain-modeling adds Payment to GLOSSARY.md. The provider choice is hard to reverse and a real trade-off, so it offers an ADR."),
        ("m_spec", "You type /to-spec. It turns the conversation into a spec on the tracker."),
        ("m_tickets", "You type /to-tickets. The spec becomes tracer-bullet tickets with blocking edges."),
        ("m_impl", "You type /implement #ticket."),
        ("m_tdd", "/implement calls tdd through the Skill tool: red, then green. Refactoring waits for the review."),
        ("m_commit", "It commits to the current branch before any review."),
        ("m_review", "It calls code-review through the Skill tool."),
        ("ms_std", "Standards and Spec sub-agents run in parallel; fixes are committed on top."),
        ("m_pr", "You ask for a PR. The pr skill loads from its description."),
        ("m_retro", "After the session you type /retro."),
    ],
    "osmani": [
        ("a_meta", "using-agent-skills may load first from its description. Its session-start hook isn't wired on Claude Code."),
        ("a_spec", "You type “/spec pay invoices by card”. It asks questions and writes SPEC.md."),
        ("a_plan", "You type /plan. It writes tasks/plan.md and tasks/todo.md and waits for your review."),
        ("a_build", "You type /build (or /build auto). It works one task at a time."),
        ("a_tdd", "/build invokes test-driven-development: RED, GREEN, full suite, commit."),
        ("a_review", "You type /review. Five axes, findings labelled Critical to Nit."),
        ("a_git", "git-workflow-and-versioning loads from its description when committing or opening a PR."),
        ("a_adr", "documentation-and-adrs loads from its description: picking a payment provider is an architecture decision worth an ADR."),
        ("a_ship", "You type /ship."),
        ("a_launch", "/ship invokes shipping-and-launch for the pre-launch checklist."),
        ("as_cr", "/ship spawns code-reviewer, security-auditor and test-engineer in one turn."),
        ("a_decision", "It merges the three reports into GO or NO-GO with a rollback plan."),
    ],
}

# ---------------- gstack ----------------
G = "garrytan_gstack/"
REPOS["gstack"] = {"name": "gstack", "author": "Garry Tan", "repo": "garrytan/gstack", "prefix": G,
                   "model": "Commands, enforced by hooks",
                   "summary": "You type a command per phase, as with agent-skills. /autoplan opens the plan reviews as files, /review fans out to specialist subagents, and /gstack-ship is a release pipeline numbered through Step 22. Hooks registered at setup ask before destructive commands and block a skill once if it tries to finish without its declared outputs."}

OH, DH, AP = G + "office-hours/SKILL.md", G + "office-hours/sections/design-and-handoff.md", G + "autoplan/SKILL.md"
RV, ARMY, SH, SS = G + "review/SKILL.md", G + "review/sections/review-army.md", G + "ship/SKILL.md", G + "ship/sections/"
GREADME, ROUTE = G + "README.md", G + "docs/skill-routing-and-contracts.md"

node("g_office", "gstack", "/office-hours", "manual",
     "You type it first: the README says “Start with `/office-hours`.” It is also model-invocable from its description (“brainstorm this, is this worth building”).",
     "Challenges the premise before any solution. A hard gate forbids code: its only output is a design doc, or a decision memo. The doc lists Premises, Approaches Considered and a Recommended Approach.",
     [OH, DH])
node("g_hooks", "gstack", "Hooks (set up by ./setup)", "hook",
     "./setup registers the ones that are switched on in ~/.claude/settings.json. They fire on events (a prompt, a shell command, the agent stopping), not because a skill names them.",
     "Skill contracts (Stop hook, on by default): when a skill that declares outputs tries to stop without them, the hook blocks once and names what is missing; a second stop is allowed and logged as a miss. Destructive-command check (PreToolUse on Bash, on by default): /careful's check in every session. Skill routing (UserPromptSubmit, off by default): matches your prompt to a skill's triggers: list and names that skill.",
     [ROUTE, G + "careful/SKILL.md"])
node("g_design", "gstack", "Design doc", "outcome",
     "Written by /office-hours to ~/.gstack/projects/<slug>/, outside the repo. Inside a git repository it also writes a copy to docs/designs/, which you commit yourself.",
     "The handoff to planning: /autoplan reads its problem statement, constraints and chosen approach.",
     [DH])
node("g_autoplan", "gstack", "/autoplan", "manual",
     "You type it after /office-hours. It has no disable flag, but gstack's default setting auto-invokes only /office-hours, /review, /qa and /gstack-ship. It looks for the branch's design doc first.",
     "Runs the plan reviews in order and decides routine calls itself; only taste and scope calls come back to you, in one approval. A Claude adversarial subagent, and Codex if enabled, add outside voices.",
     [AP])
node("g_planrev", "gstack", "CEO · design · DX · eng reviews", "chained",
     "/autoplan opens each review skill as a file at phase entry (“Phase 1: …/plan-ceo-review/SKILL.md”). Design and DX run only when the plan has UI or developer-tool scope. Each can also be typed alone.",
     "CEO rethinks the problem and scope; design rates each dimension 0–10; DX reviews the developer experience; eng locks architecture, data flow, edge cases and the test plan.",
     [G + "plan-ceo-review/SKILL.md", G + "plan-design-review/SKILL.md", G + "plan-devex-review/SKILL.md", G + "plan-eng-review/SKILL.md"])
node("g_build", "gstack", "Your agent builds", "manual",
     "You approve the plan and say build (README: “Approve plan. Build it.”). gstack has no build skill of its own.",
     "The host agent writes the code. /build-check can run along the way.",
     [], note="No file: gstack leaves the building to your agent.")
node("g_buildcheck", "gstack", "/build-check", "model",
     "Description: “Use when coding: run the checks and tests /gstack-ship picks until green.” Under gstack's default setting you type it; it runs unprompted only with proactive: all or the routing hook.",
     "Runs typecheck, lint, build and the tests the change needs; fixes and reruns until green, or says why it could not verify.",
     [G + "build-check/SKILL.md"])
node("g_review", "gstack", "/review", "manual",
     "You type it on your diff, branch or PR. Also model-invocable (“review my changes”).",
     "A critical pass, then a Review Army of specialist subagents matched to the diff, an adversarial subagent and an outside voice. Fixes the obvious findings and asks about the rest.",
     [RV, ARMY],
     hook="Stop hook (on by default): /review declares a contract. If it tries to stop before dispatching its specialists, the adversarial pass and the outside voice, the hook blocks once and names what is missing.")
node("gs_army", "gstack", "Specialists + adversarial + outside voice", "sub",
     "/review's contract: one Agent dispatch per specialist it names, plus an adversarial pass whose prompt says “Think like an attacker and a chaos engineer”.",
     "Each returns findings and /review merges them. A red-team specialist joins when the diff is over 200 lines or a specialist finds a critical issue. The outside voice runs on Codex when it is set up.",
     [ARMY, RV])
node("g_qa", "gstack", "/qa", "manual",
     "You type it with a URL (“/qa https://staging.myapp.com”). Also model-invocable (“test the site”).",
     "Opens a real browser, reproduces bugs, fixes the cause, adds a regression test where it can, re-verifies, and logs learnings.",
     [G + "qa/SKILL.md"])
node("g_ship", "gstack", "/gstack-ship", "manual",
     "You type it. Also model-invocable (“ship it, create a pr”).",
     "A pipeline numbered through Step 22, in one skill. The parent owns advancement: each step's gates must clear before the next, and a repair re-runs the steps it affects. Shown here as its main stages.",
     [SH])
node("g_s_tests", "gstack", "Merge base · tests · coverage", "chained",
     "Step 3 merges the base branch before tests; Steps 4–7 follow.",
     "Runs the test suites (and evals when prompt files changed), then audits test coverage of the diff.",
     [SS + "tests.md", SS + "test-coverage.md"])
node("g_s_scope", "gstack", "Plan completion + scope drift", "chained",
     "Step 8 in /gstack-ship's section index.",
     "Checks the plan's items against the diff and flags drift or creep.",
     [SS + "plan-completion.md"])
node("g_s_review", "gstack", "Pre-landing review", "chained",
     "Step 9 runs the review and specialist dispatch; Step 10 triages review-bot comments; Step 11 runs the adversarial pass.",
     "Reuses /review's Review Army. Step 11 also logs learnings.",
     [SS + "review-army.md", SS + "adversarial.md"])
node("g_s_release", "gstack", "Version · CHANGELOG · docs audit", "chained",
     "Steps 12–15: version bump, CHANGELOG, TODOS.md, a documentation audit on every ship, bisectable commits.",
     "Then a verification gate (Step 16) before the final push.",
     [SS + "changelog.md", SS + "documentation.md"])
node("g_pr", "gstack", "PR opened", "outcome",
     "Steps 17–19: push, then create the PR.",
     "Opens with up to three plain lines: what changed for a user, why, and what the reader must do. Folded below, among others: What changed, Blast radius, Test coverage, Pre-landing review, Exploratory QA, Scope drift, Plan completion, Linked spec, Verification results, Documentation. Machine-read lines go in a collapsed Agent notes section.",
     [SS + "pr-body.md"])
node("g_land", "gstack", "/land-and-deploy", "manual",
     "You type it. The only skill in this flow with disable-model-invocation: true.",
     "Pre-merge checks, merge, wait for CI and the deploy, canary-check production, revert if needed, then a deploy report.",
     [G + "land-and-deploy/SKILL.md"])
node("g_retro", "gstack", "/retro (weekly)", "manual",
     "You type it. Description: “Weekly engineering retrospective.”",
     "Covers what shipped across the week, streaks and test health, not a single session.",
     [G + "retro/SKILL.md"])
node("g_learn", "gstack", "/learn", "manual",
     "You type it (“show learnings”). Most skills write learnings as they run, /review, /qa and /gstack-ship among them.",
     "Shows and manages the project's learnings. Each learning names its files, so stale ones can be flagged.",
     [G + "learn/SKILL.md", SS + "adversarial.md"])

KIND.update({"g_hooks": "hook", "g_build": "step", "g_s_tests": "step", "g_s_scope": "step",
             "g_s_review": "step", "g_s_release": "step"})

COLUMNS["gstack"] = {
    "start": [["g_office", "g_hooks"]],
    "shape": [["g_design"]],
    "plan": [["g_autoplan"], ["g_planrev"]],
    "build": [["g_build"], ["g_buildcheck"]],
    "review": [["g_review", "gs_army"], ["g_qa"]],
    "ship": [["g_ship"], ["g_s_tests"], ["g_s_scope"], ["g_s_review"], ["g_s_release"], ["g_pr"]],
    "merge": [["g_land"]],
    "wrapup": [["g_retro", "g_learn"]],
}

edge("g_office", "g_design", "step", "only output", q=(OH, "Your only output is a design doc"))
edge("g_design", "g_autoplan", "you", "you type /autoplan", q=(AP, "If a design doc exists, read it"))
edge("g_autoplan", "g_planrev", "call", "opens each as a file", q=(AP, "Phase 1: `~/.claude/skills/gstack/plan-ceo-review/SKILL.md`"))
edge("g_planrev", "g_build", "you", "you approve and say build", q=(GREADME, "Approve plan. Build it."))
edge("g_build", "g_buildcheck", "desc", "while coding", True, (G + "build-check/SKILL.md", "Use when coding: run the checks and tests /gstack-ship picks until green."))
edge("g_build", "g_review", "you", "you type /review", q=(RV, "Use when you review a diff before it lands"))
edge("g_review", "gs_army", "spawn", "fan-out", q=(RV, "Think like an attacker and a chaos engineer"))
edge("g_review", "g_qa", "you", "you type /qa", q=(G + "qa/SKILL.md", "Use when you test the site, API or CLI and fix bugs."))
edge("g_qa", "g_ship", "you", "you type /gstack-ship", q=(SH, "Ship it: merge the base, run tests, review the diff, bump VERSION and CHANGELOG, push and create a PR."))
edge("g_ship", "g_s_tests", "step", "Steps 3–7", q=(SH, "Merge the base branch (BEFORE tests)"))
edge("g_s_tests", "g_s_scope", "step", "Step 8", q=(SH, "auditing plan completion, verification, and scope drift (Step 8)"))
edge("g_s_scope", "g_s_review", "step", "Steps 9–11", q=(SH, "the pre-landing review and specialist dispatch (Step 9)"))
edge("g_s_review", "g_s_release", "step", "Steps 12–16", q=(SH, "Step 12: Version bump (auto-decide)"))
edge("g_s_release", "g_pr", "step", "Steps 17–19", q=(SS + "pr-body.md", "Step 19: Create PR/MR"))
edge("g_pr", "g_land", "you", "you type /land-and-deploy", q=(G + "land-and-deploy/SKILL.md", "When the user types `/land-and-deploy`, run this skill."))
edge("g_pr", "g_retro", "you", "weekly", q=(G + "retro/SKILL.md", "Weekly engineering retrospective."))
edge("g_pr", "g_learn", "you", "you type /learn", q=(G + "learn/SKILL.md", "Manage project learnings."))

RUNS["gstack"] = [
    ("g_office", "You type “/office-hours pay invoices by card”. It pushes back on the framing and writes a design doc. No code yet."),
    ("g_design", "The design doc goes to ~/.gstack/projects/<slug>/, with the approaches considered and the one recommended."),
    ("g_autoplan", "You type /autoplan. It reads the design doc and runs the plan reviews in order."),
    ("g_planrev", "The pay page gives it UI scope, so it opens the CEO, design and eng review skills as files and brings you the taste calls in one approval."),
    ("g_build", "You approve the plan and say build. Your own agent writes the code."),
    ("g_review", "You type /review on the diff."),
    ("gs_army", "Specialist subagents, an adversarial pass and an outside voice review it. If /review tries to stop without them, the Stop hook blocks once."),
    ("g_qa", "You type /qa with the staging URL. It pays a test invoice in a browser, finds a bug, fixes it and adds a test."),
    ("g_ship", "You type /gstack-ship."),
    ("g_s_tests", "It merges the base branch, runs the tests and audits coverage."),
    ("g_s_scope", "It checks the plan's items against the diff for drift."),
    ("g_s_review", "It runs the pre-landing review again and triages review-bot comments."),
    ("g_s_release", "It bumps the version, writes the CHANGELOG and audits the docs."),
    ("g_pr", "The PR opens: up to three plain lines on top, the evidence folded below."),
    ("g_land", "When you're ready, you type /land-and-deploy to merge, deploy and check production."),
]

# Opt-in hooks in the other systems, shown as a badge on the step they touch.
NODES["a_meta"]["hook"] = "SessionStart hook (opt-in): hooks/session-start.sh can inject this skill at session start. No plugin manifest registers it, so you wire it up yourself."
NODES["a_simplify"]["hook"] = "Opt-in hooks (PreToolUse on Read, PostToolUse on Edit and Write, Stop): hooks/simplify-ignore.sh swaps blocks you mark with simplify-ignore-start and simplify-ignore-end for placeholders, so the model never sees them."
NODES["a_simplify"]["files"].append(A + "hooks/SIMPLIFY-IGNORE.md")

# What makes each system distinct. Each point cites a quote that build.py checks.
SMYW = P + "skills/show-me-your-work/SKILL.md"
UNIQUE = {
    "pstack": [
        ("One command, then the chain runs itself", "You type /poteto-mode once. It picks a playbook and copies its steps into the todo list; the steps and poteto-mode's standing triggers name the skills to read, through to an open PR.",
         (PM, "Copy its steps into the todolist tool first.")),
        ("Skills are read as files", "Almost every skill sets disable-model-invocation: true, so the agent never invokes them on its own. It opens them as files when a playbook or poteto-mode names them.",
         (PM, "Bundled skills live at `../<name>/SKILL.md` from this file")),
        ("Delegation is mandatory", "In the Feature playbook the parent designs and reviews; a subagent writes the code, or several compete in an arena. The gain is review separation, not lines saved.",
         (FEAT, "Mandatory: no skip-with-reason escape")),
        ("Only an outsider's verdict counts", "Before landing, one verifier per PR runs the change as a user would. The author's own check doesn't count.",
         (P + "skills/poteto-mode/playbooks/shipping.md", "Only a verdict from an agent that did not write the code counts")),
        ("A decision log reviewed by another vendor", "show-me-your-work keeps a TSV of decisions. Before handoff the agent audits it against the transcript, then a model from a different vendor reviews the trail.",
         (SMYW, "spawn a subagent on another vendor's model than the one that did the work")),
    ],
    "pocock": [
        ("Tickets carry their own dependency graph", "Each ticket declares the tickets that block it, so the tickets form a graph, not a list. /implement-spec works whatever is unblocked in parallel and starts more implementers as tickets finish.",
         (MIS, "They are a **task graph** with blocking relationships between them.")),
        ("Composition by explicit Skill-tool calls", "Inside a phase, skills call each other by name. /grill-with-docs is a single line that calls two skills.",
         (GWD, 'Call the Skill tool twice, for "grilling" and "domain-modeling".')),
        ("Commit first, then review", "/implement commits before code-review runs; review fixes are committed on top.",
         (MI, "Once done, commit your work to the current branch.")),
        ("ADRs only when they earn it", "domain-modeling offers an ADR only if the decision is hard to reverse, surprising without context, and the result of a real trade-off.",
         (M + "skills/engineering/domain-modeling/SKILL.md", "Only offer to create an ADR when all three are true")),
        ("PRs rated as one-way or two-way doors", "The pr skill asks whether a change can be walked back, to set how carefully it should be reviewed.",
         (M + "skills/engineering/pr/SKILL.md", "Describe whether it's a one-way or two-way door.")),
        ("Retros fix the environment, not the code", "/retro suggests changes to the agent's environment. For a mechanical mistake it prefers a lint rule, hook or CI check over a written rule; judgement calls go to CODING_STANDARDS.md.",
         (M + "skills/engineering/retro/SKILL.md", "Default to building the check over writing the rule.")),
    ],
    "osmani": [
        ("Thin commands, thick skills", "Most slash commands name the skill to invoke and add a short checklist; the method lives in the skills. /ship and /build auto are the exceptions and carry their own orchestration.",
         (A + ".claude/commands/spec.md", "Invoke the agent-skills:spec-driven-development skill.")),
        ("Stops before anything it can't undo", "/build auto pauses for sign-off on auth, data migrations, payments, deletions, deploys, secrets, or anything git revert can't undo.",
         (A + ".claude/commands/build.md", "anything you can't undo with `git revert`")),
        ("A launch decision, not a PR", "/ship fans out to three persona subagents in one turn and ends with GO or NO-GO in the conversation. A rollback plan is required before GO. No command opens a PR, merges or deploys.",
         (SHIP, "The rollback plan is mandatory before any GO decision.")),
        ("Critical means NO-GO by default", "Any Critical finding from a persona blocks the launch unless you accept the risk.",
         (SHIP, "If any persona returns a Critical finding, the default verdict is NO-GO")),
        ("Built for many agents", "The skills install into Claude Code, Cursor, Codex, Copilot and others, and load from their descriptions. The slash commands and persona subagents are Claude Code's.",
         (A + "README.md", "installs into 70+ agents")),
    ],
    "gstack": [
        ("Hooks enforce the process", "A Stop hook blocks a skill once if it tries to finish without its declared outputs; a PreToolUse hook asks before destructive commands. Both are on by default after setup.",
         (ROUTE, "When the model tries to stop without them, the hook blocks once and names what is missing.")),
        ("Measured, and it deletes what loses", "gstack tests itself against the same model running without it and has removed two skills that lost. The README publishes numbers for /review and the guard, and says the plan reviews have not shown a measured gain yet.",
         (GREADME, "We delete what loses.")),
        ("A release pipeline in one skill", "/gstack-ship runs steps numbered through 22: merge base, tests, coverage, plan completion and scope drift, review, bot comments, version, CHANGELOG, docs audit, verification gate, PR.",
         (SH, "Advance only after the current item's gates clear.")),
        ("PR body for people first, machines last", "Up to three plain lines on top; evidence folded below; machine-read lines collapsed at the end. The linked spec issue gets “Closes #N” only if every spec criterion was verified.",
         (SS + "pr-body.md", "the end is for machines")),
        ("No code until the premise is challenged", "/office-hours runs under a hard gate: it may not write code or invoke an implementation skill. It questions the problem first, and its only output is a design doc or a one-page decision memo.",
         (OH, "Do NOT invoke any implementation skill, write any code, scaffold any project, or take any implementation action.")),
        ("Decisions stay outside the PR", "The design doc records approaches considered and the one chosen. It lives in ~/.gstack, with an uncommitted copy in docs/designs/, and the PR body has no decisions section.",
         (DH, "## Approaches Considered")),
    ],
}

# ---------------- In their own words ----------------
# Authors' own words from talks, podcasts, their videos and (kind "written") their posts. No third-party takes.
# `file` is the local transcript under research/transcripts/ (gitignored); build.py re-checks each quote
# against it when present and takes the timestamp from it. `t` is the fallback start second.
SOURCES = {
    "tan_aie": dict(sys="pstack", title="All Code Is Slop (Except Mine)", where="AI Engineer", date="2026-11", kind="talk", yt="O_zcc6Xl12g", file="tan/aie_tr.txt"),
    "tan_pocock": dict(sys="pstack", title="Poteto on shipping 1,000s of PRs a month", where="Matt Pocock live", date="2026-10", kind="interview", yt="MN9dGgmLyso", file="tan/MN9dGgmLyso.txt"),
    "mp_keynote": dict(sys="pocock", title="Software Fundamentals Matter More Than Ever", where="AI Engineer Europe", date="2026-04", kind="talk", yt="v4F1gFy-hqg", file="pocock/v4F1gFy-hqg.txt"),
    "mp_workshop": dict(sys="pocock", title="Full Walkthrough: Workflow for AI Coding", where="AI Engineer Europe workshop", date="2026-04", kind="talk", yt="-QFHIoCo-Ko", file="pocock/-QFHIoCo-Ko.txt"),
    "mp_v13": dict(sys="pocock", title="New Skills! v1.3: /pr, /implement-spec, /retro", where="YouTube", date="2026-10", kind="video", yt="BsJGo1wFTvQ", file="pocock/BsJGo1wFTvQ.txt"),
    "mp_ready": dict(sys="pocock", title="Your codebase is NOT ready for AI", where="YouTube", date="2026-02", kind="video", yt="uC44zFz7JSM", file="pocock/uC44zFz7JSM.txt"),
    "ao_aie": dict(sys="osmani", title="The engineer of the future is the person who chooses what is worth doing.", where="AI Engineer World's Fair", date="2026", kind="talk", yt="n97BCfyFIvw", file="osmani-and-garrytan/aie_tr.txt"),
    "ao_skills": dict(sys="osmani", title="Agent Skills", where="addyosmani.com", date="2026-05", kind="written", url="https://addyosmani.com/blog/agent-skills/", file="osmani-and-garrytan/skills.txt"),
    "ao_review": dict(sys="osmani", title="Agentic Code Review", where="addyosmani.com", date="2026-06", kind="written", url="https://addyosmani.com/blog/agentic-code-review/", file="osmani-and-garrytan/review.txt"),
    "ao_intent": dict(sys="osmani", title="The Intent Debt", where="addyosmani.com", date="2026-06", kind="written", url="https://addyosmani.com/blog/intent-debt/", file="osmani-and-garrytan/p_intent-debt.txt"),
    "gt_team": dict(sys="gstack", title="How to Make Claude Code Your AI Engineering Team", where="Y Combinator", date="2026-04", kind="talk", yt="wkv2ifxPpF8", file="osmani-and-garrytan/yt_wkv2ifxPpF8.txt"),
    "gt_own": dict(sys="gstack", title="Own Your Intelligence", where="Startup School 2026", date="2026-08", kind="talk", yt="eRrc1pUY5oU", file="osmani-and-garrytan/c_eRrc1pUY5oU.txt"),
    "gt_brain": dict(sys="gstack", title="Every company should have a Brain", where="AI Engineer", date="2026-07", kind="talk", yt="eBUyTS7SzV4", file="osmani-and-garrytan/c_eBUyTS7SzV4.txt"),
    "gt_lightcone": dict(sys="gstack", title="Tokenmaxxing", where="Lightcone podcast", date="2026-05", kind="podcast", yt="57lDpTwiW6g", file="osmani-and-garrytan/c_57lDpTwiW6g.txt"),
    "gt_tbpn": dict(sys="gstack", title="I am 90x of myself", where="TBPN", date="2026-04", kind="podcast", url="https://www.tbpndigest.com/story/2026-04-01/garry-tan-i-am-90x-of-myself-g-stack-hits-60k-github-stars-30k-daily-users-as-tan-evangelizes-ai-native-software-development/transcript", file="osmani-and-garrytan/tbpn.txt"),
}

QUOTES = {  # id: (source, verbatim text as captioned, fallback start second)
    "tan_trust": ("tan_aie", "I think of it as all about trust. not blind trust, but investing in your agents environment so you can trust that your agents are going to do the right thing.", 60),
    "tan_tools": ("tan_pocock", "trust to me is really about trust in your own tools.", 3690),
    "tan_verify": ("tan_aie", "runtime verification. Uh, which is just a fancy way of saying giving your agent a way to run the code for itself and use debugging tools that you know, human developers use as well", 600),
    "tan_check": ("tan_aie", "whenever you're correcting your agent, think about how you can make that a deterministic check instead of adding another line to your rules", 180),
    "tan_reproducible": ("tan_aie", "it's far more reproducible when it's in code and it lets you trust it more.", 180),
    "tan_artifacts": ("tan_aie", "our code review process has now really shrunk into looking at verification artifacts instead. So things like videos, screenshots, diagrams, formal verification.", 570),
    "tan_formal": ("tan_aie", "it's certainly not a silver bullet and we're treating it as another tool, another layer in our agents uh environment.", 660),
    "tan_comments": ("tan_aie", "So what seems well-intentioned, you know, like I'm going to tell the the next agent not to do something, never ends up actually being anything that you can trust.", 510),
    "tan_slop": ("tan_aie", "if your inner coding loop uh produces slop, then automating that loop just produces more slop", 930),
    "tan_owner": ("tan_pocock", "you are not writing the code yourself anymore. You have agents, right? But you as the human are still responsible for the final outcome", 870),
    "tan_rule": ("tan_aie", "if you do this enough times, you'll find that you have just less things to look out for in code review.", 540),
    "mp_cheap": ("mp_keynote", "I think code is not cheap. In fact, bad code is the most expensive it's ever been.", 237),
    "mp_align": ("mp_workshop", "But planning, this alignment phase, has to be human in the loop. Has to be.", 1621),
    "mp_destination": ("mp_workshop", "We need something to document the destination. And we need something to document the journey.", 1775),
    "mp_feedback": ("mp_keynote", "The rate of feedback is your speed limit", 658),
    "mp_interface": ("mp_keynote", "Design the interface, delegate the implementation.", 986),
    "mp_retro": ("mp_v13", "No, you don't want to automate this.", 778),
    "mp_strategic": ("mp_keynote", "You need someone thinking on the strategic level. And that's you.", 1055),
    "mp_codebase": ("mp_ready", "Your code base, way more than the prompts that you use, way more than your agents.md file, is the biggest influence on AI's output.", 7),
    "mp_evidence": ("mp_v13", "without asking for hard evidence it's very easy for agents to say yeah that probably works cuz I've read the code", 375),
    "mp_reviewer": ("mp_workshop", "the reviewer will be dumber than the thing that actually implemented it.", 3965),
    "ao_explain": ("ao_aie", "Explain it or don't ship it.", 973),
    "ao_loop": ("ao_aie", "That inner loop is capability. The outer loop is agency.", 921),
    "ao_boundary": ("ao_aie", "The boundary is evidence and responsibility.", 963),
    "ao_bandwidth": ("ao_aie", "Your cognitive bandwidth does not parallelize.", 735),
    "ao_defend": ("ao_aie", "someone has to understand the work well enough to defend it.", 973),
    "ao_process": ("ao_skills", "Process over prose. Workflows over reference. Steps with exit criteria over essays without them.", None),
    "ao_notdocs": ("ao_skills", "A skill is not reference documentation.", None),
    "ao_bigpr": ("ao_skills", "Big PRs don't get reviewed; they get rubber-stamped.", None),
    "ao_decisionlog": ("ao_review", "Have the agent state what it was trying to do and what it ruled out, capture that as a decision log on the PR", None),
    "ao_intent": ("ao_intent", "An agent can't generate intent, because intent is the one input that has to come from you.", None),
    "gt_workforce": ("gt_brain", "you're not writing software, you're hiring, training, and managing a workforce made of markdown.", 358),
    "gt_team": ("gt_team", "the way to get agents to do real work is the same way humans have always done it, as a team, with roles, with process, with review.", 49),
    "gt_thin": ("gt_team", "The scaffolding should be trivially thin.", 131),
    "gt_loop": ("gt_lightcone", "I never want to be entirely out of the loop. I just want the machine to do the stuff that I don't want to do.", 1147),
    "gt_tests": ("gt_lightcone", "if it's not tested and you're just throwing users in there, like, it's slop.", 1420),
    "gt_understanding": ("gt_lightcone", "needs to supply their understanding of what's going on, what are we building.", 1128),
    "gt_oneoff": ("gt_own", "Never do one-off work.", 1636),
    "gt_latent": ("gt_own", "Some computation belongs in latent space.", 1096),
    "gt_qa": ("gt_tbpn", "now I'm just a blackbox QA engineer for the robots.", None),
}

VOICES = {
    "pstack": dict(who="Lauren Tan", thesis="tan_tools", beliefs=[
        ("Trust is earned through the environment", "tan_trust"),
        ("Verification: the agent runs the real thing", "tan_verify"),
        ("Rules go in code before prose", "tan_check"),
        ("Review shrinks to verification artifacts", "tan_artifacts"),
    ], note=("On formal verification", "tan_formal")),
    "pocock": dict(who="Matt Pocock", thesis="mp_cheap", beliefs=[
        ("Alignment is human work", "mp_align"),
        ("Hand off a destination and a journey", "mp_destination"),
        ("Feedback loops set the speed", "mp_feedback"),
        ("Humans design, agents implement", "mp_interface"),
    ]),
    "osmani": dict(who="Addy Osmani", thesis="ao_explain", beliefs=[
        ("Humans own the outer loop", "ao_loop"),
        ("The line is evidence, not a glance", "ao_boundary"),
        ("Attention doesn't scale with agents", "ao_bandwidth"),
        ("Skills are workflows, not reference", "ao_process"),
    ]),
    "gstack": dict(who="Garry Tan", thesis="gt_workforce", beliefs=[
        ("Agents work like a team", "gt_team"),
        ("Thin harness, fat skills", "gt_thin"),
        ("Stay in the loop, hand off the chores", "gt_loop"),
        ("Never do one-off work", "gt_oneoff"),
    ]),
}

# Where they meet: the same question, answered by each author.
MEET = [
    ("What the human keeps", {"pstack": "tan_owner", "pocock": "mp_strategic", "osmani": "ao_defend", "gstack": "gt_understanding"}),
    ("Where the rules should live", {"pstack": "tan_reproducible", "pocock": "mp_codebase", "osmani": "ao_notdocs", "gstack": "gt_latent"}),
    ("What review needs", {"pstack": "tan_rule", "pocock": "mp_evidence", "osmani": "ao_decisionlog", "gstack": "gt_tests"}),
]

# Quotes shown in a step's panel, where the author speaks to that step.
NODE_QUOTES = {
    "p_verify": ["tan_verify"], "p_nocomments": ["tan_comments"], "p_impl": ["tan_slop"], "p_pr": ["tan_artifacts"],
    "m_grill": ["mp_align"], "m_spec": ["mp_destination"], "m_tickets": ["mp_destination"], "m_tdd": ["mp_feedback"],
    "m_review": ["mp_reviewer"], "m_retro": ["mp_retro"], "m_pr": ["mp_evidence"],
    "a_spec": ["ao_intent"], "a_review": ["ao_bigpr"], "a_ship": ["ao_explain"], "a_adr": ["ao_decisionlog"],
    "g_office": ["gt_understanding"], "g_qa": ["gt_qa"], "g_s_tests": ["gt_tests"],
}

# ---------------- Artifacts and loops ----------------
# An artifact is a record a step writes and later steps read: a spec, tickets, ADRs, a decision log, a PR body.
#   kind:  intent | plan | decisions | review | pr | lessons | other
#   where: repo | tracker | pr | outside (on disk but outside the repo, or not committed) | session (lost when it ends)
#   q:     one or more (file, exact quote) pairs backing where it lives and who writes or reads it; build.py checks them.
ARTIFACTS = {}
def artifact(id, sys, name, kind, where, writers=(), readers=(), what="", q=()):
    ARTIFACTS[id] = dict(id=id, sys=sys, name=name, kind=kind, where=where, writers=list(writers),
                         readers=list(readers), what=what, q=list(q))

# A loop repeats a group of steps: one build per story, implement until converged.
LOOPS = []
def loop(sys, nodes, label, q=None):
    LOOPS.append(dict(sys=sys, nodes=list(nodes), label=label, q=q))

# ---- artifacts: pstack ----
REFL = P + "skills/reflect/SKILL.md"
artifact("pa_todo", "pstack", "Todo list", "plan", "session", ["p_mode", "p_checkpoint"], ["p_impl"],
         "The playbook's steps, copied into the agent's todo list. The throughput checkpoint adds four items.",
         [(PM, "Copy its steps into the todolist tool first."), (FEAT, "3. Write the throughput checkpoint as four todo items.")])
artifact("pa_decisions", "pstack", "decisions.tsv", "decisions", "outside", ["p_smyw"], [],
         "One row per decision: ts, phase, decision, why, evidence, result. The agent audits it and a model from another vendor reviews it before handoff. Left out of git unless a reviewer needs it.",
         [(SMYW, "By default the log is a working artifact, not committed. Keep it at `decisions.tsv` in the work dir")])
artifact("pa_commits", "pstack", "Small ordered commits", "other", "repo", ["p_verify"], ["p_openpr"],
         "Each unit is built, verified and committed before the next; Opening a PR rebases them into landable commits.",
         [(FEAT, "Rebase into small, ordered commits."), (OPR, "Rebase into small, landable commits.")])
artifact("pa_prbody", "pstack", "PR body", "pr", "pr", ["p_writing"], [],
         "Why · What changed · Scope · Tradeoffs (only rejected alternatives a reviewer would ask about) · Blast Radius · Verification.",
         [(OPR, "Body: a one-minute briefing under 40 lines")])
artifact("pa_verdict", "pstack", "Verifier verdict", "review", "pr", ["ps_verifier"], ["p_ship"],
         "PASS, PASS+NOTES or FAIL, posted on the PR by an agent that did not write the code. Only the verified run lands.",
         [(P + "skills/poteto-mode/playbooks/shipping.md", "posts `PASS`, `PASS+NOTES`, or `FAIL` on that PR"),
          (P + "skills/poteto-mode/playbooks/shipping.md", "Land only the contiguous verified run rooted at the bottom.")])
artifact("pa_skilledits", "pstack", "Edits to skills", "lessons", "repo", ["p_reflect"], [],
         "Each durable lesson becomes an edit to a copy of an existing skill, in the project or user skill folder, after you approve. reflect never pushes or opens a PR.",
         [(REFL, "route each to a concrete edit on an existing skill"), (REFL, "show its destination")])

# ---- artifacts: Pocock ----
DM = M + "skills/engineering/domain-modeling/SKILL.md"
TDD = M + "skills/engineering/tdd/SKILL.md"
artifact("ma_glossary", "pocock", "GLOSSARY.md", "other", "repo", ["m_domain"], ["m_tdd", "m_spec", "m_tickets"],
         "The project's domain language, updated inline while grilling. Later skills write tests, specs and tickets in its vocabulary.",
         [(DM, "If no `GLOSSARY.md` exists, create one when the first term is resolved."), (TDD, "read `GLOSSARY.md` (if it exists)")])
artifact("ma_adr", "pocock", "docs/adr/", "decisions", "repo", ["m_domain"], ["m_tdd"],
         "Architecture decision records, offered only when a decision is hard to reverse, surprising without context, and a real trade-off.",
         [(DM, "If no `docs/adr/` exists, create it when the first ADR is needed."), (DM, "Only offer to create an ADR when all three are true"),
          (TDD, "respect ADRs in the area you're touching")])
artifact("ma_spec", "pocock", "Spec (issue)", "intent", "tracker", ["m_spec"], ["m_tickets", "ms_spec"],
         "The destination: the conversation synthesized into a spec on the configured tracker (issues, or local files under .scratch/). The Spec reviewer checks the code against it.",
         [(M + "skills/engineering/to-spec/SKILL.md", "publish it to the project issue tracker"),
          (M + "skills/engineering/code-review/SKILL.md", "does the code match what the originating issue/spec asked for?")])
artifact("ma_tickets", "pocock", "Tickets", "plan", "tracker", ["m_tickets"], ["m_impl", "m_implspec"],
         "The journey: tracer-bullet tickets, each naming the tickets that block it. On a local tracker they are files under .scratch/.",
         [(M + "skills/engineering/to-tickets/SKILL.md", "published to the configured tracker"), (MI, "fetch it from the issue tracker")])
artifact("ma_commits", "pocock", "Commits", "other", "repo", ["m_commit"], ["m_review"],
         "Committed before review; code-review reads the changes since a fixed point, and fixes are committed on top.",
         [(MI, "Once done, commit your work to the current branch."), (M + "skills/engineering/code-review/SKILL.md", "Review the changes since a fixed point")])
artifact("ma_prbody", "pocock", "PR body", "pr", "pr", ["m_pr"], [],
         "Summary as the smallest visual, Evidence before and after, Merge Danger: one-way or two-way door.",
         [(M + "skills/engineering/pr/SKILL.md", "## Merge Danger"), (M + "skills/engineering/pr/SKILL.md", "Describe whether it's a one-way or two-way door.")])
artifact("ma_handoff", "pocock", "Handoff doc", "other", "outside", ["m_handoff"], [],
         "A portable summary for a fresh agent, saved to the OS temp directory. It points to specs, ADRs and commits instead of copying them.",
         [(M + "skills/productivity/handoff/SKILL.md", "Save to the temporary directory of the user's OS")])
artifact("ma_retro", "pocock", "Retro suggestions", "lessons", "session", ["m_retro"], [],
         "Improvements to the agent's environment (checks, navigation, standards), presented most severe first for you to act on.",
         [(M + "skills/engineering/retro/SKILL.md", "Present these candidates to the user, in order of severity.")])

# ---- artifacts: Osmani ----
artifact("oa_spec", "osmani", "SPEC.md", "intent", "repo", ["a_spec"], ["a_plan", "a_build"],
         "The spec in the project root; a change gets a delta spec instead of an overwrite. /build auto refuses to start without one.",
         [(A + ".claude/commands/spec.md", "Save the spec as SPEC.md in the project root"), (A + ".claude/commands/build.md", "Require a spec.")])
artifact("oa_plan", "osmani", "tasks/plan.md + todo.md", "plan", "repo", ["a_plan"], ["a_build"],
         "Vertical slices with acceptance criteria; the task list becomes tracker items if the project designates a tracker. /build auto reuses an existing plan only if its Source spec line matches.",
         [(A + ".claude/commands/plan.md", "Save the plan to tasks/plan.md and the task list to tasks/todo.md."),
          (A + ".claude/commands/build.md", "If there is no `tasks/plan.md`")])
artifact("oa_commits", "osmani", "Commits", "other", "repo", ["a_build", "a_git"], ["a_review"],
         "One commit per task; /review reads staged changes or recent commits.",
         [(A + ".claude/commands/build.md", "7. Commit with a descriptive message"), (A + ".claude/commands/review.md", "Review the current changes (staged or recent commits)")])
artifact("oa_review", "osmani", "Review findings", "review", "session", ["a_review"], [],
         "Five axes, each finding labelled with its severity and file:line.",
         [(A + ".claude/commands/review.md", "Categorize findings as Critical, Required, Optional, or Nit.")])
artifact("oa_adr", "osmani", "docs/decisions/", "decisions", "repo", ["a_adr"], ["a_ship"],
         "ADRs with Context, Decision, Alternatives Considered, Consequences, in the project's existing ADR location or docs/decisions/.",
         [(A + "skills/documentation-and-adrs/SKILL.md", "Store ADRs in `docs/decisions/` with sequential numbering"),
          (SHIP, "README, ADRs, changelog. Verify directly.")])
artifact("oa_decision", "osmani", "Ship decision", "review", "session", ["a_decision"], [],
         "GO or NO-GO with blockers, acknowledged risks and a rollback plan, written in the conversation.",
         [(SHIP, "## Ship Decision: GO | NO-GO")])

# ---- artifacts: gstack ----
artifact("ga_design", "gstack", "Design doc", "intent", "outside", ["g_office"], ["g_autoplan"],
         "Premises, approaches considered and the recommended one, saved under ~/.gstack/projects/<slug>/. Inside a git repository a copy is also written to docs/designs/, uncommitted.",
         [(DH, 'mkdir -p "$GSTACK_STATE_ROOT/projects/$SLUG"'), (AP, "If a design doc exists, read it")])
artifact("ga_reviewlog", "gstack", "Review log", "review", "outside", ["g_review", "g_planrev"], ["g_ship"],
         "Every review writes a record per branch; /gstack-ship shows the latest record of each kind as a readiness dashboard, and a plan review older than 7 days cannot clear a row.",
         [(G + "bin/gstack-review-log", 'export GSTACK_REVIEW_LOG="$GSTACK_REVIEW_DIR/$BRANCH-reviews.jsonl"'),
          (SH, "In pre-flight, read the review log and config to show readiness")])
artifact("ga_learnings", "gstack", "learnings.jsonl", "lessons", "outside", ["g_qa", "g_s_review"], ["g_learn"],
         "Patterns, pitfalls and preferences logged as skills run, per project under ~/.gstack.",
         [(G + "docs/skills.md", "they accumulate in `~/.gstack/projects/$SLUG/learnings.jsonl`"), (G + "learn/SKILL.md", "Manage project learnings.")])
artifact("ga_release", "gstack", "VERSION + CHANGELOG", "other", "repo", ["g_s_release"], [],
         "A version bump and a CHANGELOG entry on each ship, skipped when the repo has no version file.",
         [(SH, "bump VERSION and CHANGELOG")])
artifact("ga_prbody", "gstack", "PR body", "pr", "pr", ["g_pr"], ["g_land"],
         "Up to three plain lines for people on top; evidence folded below; machine-read lines in a collapsed Agent notes section.",
         [(SS + "pr-body.md", "the end is for machines")])
loop("pocock", ["ms_impl"], "× per ticket", (MIS, "Use a fresh **implementer subagent** for each ticket"))

# ================= Spec Kit =================

# ---------------- Spec Kit ----------------
SK = "github_spec-kit/"
REPOS["speckit"] = {"name": "Spec Kit", "author": "GitHub", "repo": "github/spec-kit", "prefix": SK,
                    "model": "One command per phase, handoffs through spec files",
                    "summary": "Conceived by Den Delimarsky and John Lam at GitHub; Manfred Riem is the lead maintainer. A CLI (specify init) installs one /speckit-<cmd> skill per phase. You type each in turn; each reads the files the last one wrote (constitution, spec, plan, tasks) and stops. Implement and converge repeat until converge reports Converged; opening the PR is left to you.",
                    "default_on": False}

CMD = SK + "templates/commands/"
SK_README, SK_CLAUDE, SK_AGENTS = SK + "README.md", SK + "src/specify_cli/integrations/claude/__init__.py", SK + "src/specify_cli/agents.py"
GITX, GITR = SK + "extensions/git/extension.yml", SK + "extensions/git/README.md"
GITF, GITC = SK + "extensions/git/commands/speckit.git.feature.md", SK + "extensions/git/commands/speckit.git.commit.md"
SK_IGNORE = SK + "src/specify_cli/shared_infra.py"
SK_COMMIT_HOOK = "Git extension (opt-in): optional speckit.git.commit before and after. It is printed for you to run, and commits only where auto_commit is enabled in git-config.yml (off by default)."

node("s_init", "speckit", "specify init", "manual",
     "You run it in a terminal after `uv tool install specify-cli`: `specify init <project> --integration claude`.",
     "Writes .specify/ (templates, scripts, memory) and renders each command template into .claude/skills/speckit-<cmd>/SKILL.md. The skills stay model-invocable unless you pass --integration-options=\"--no-model-invocation\". The handoffs: block in the templates is dropped from the skill frontmatter, so no skill invokes the next one; several only recommend it in their closing report. The git extension isn't installed.",
     [SK_README, SK_CLAUDE, SK_AGENTS])
node("s_git", "speckit", "Git extension (specify extension add git)", "hook",
     "Opt-in since v0.10.0: `specify extension add git` registers before_/after_ hooks in .specify/extensions.yml. Each /speckit-* skill reads that file and runs the mandatory hooks itself; optional ones are printed for you to run. These are Spec Kit hooks run by the agent, not Claude Code harness hooks.",
     "before_constitution → speckit.git.initialize (mandatory). before_specify → speckit.git.feature (mandatory): creates and switches to a numbered feature branch. Before and after most commands → speckit.git.commit (optional), which commits only where auto_commit is enabled. No hook on converge, and nothing pushes.",
     [GITX, GITR, GITF, GITC])
node("s_constitution", "speckit", "/speckit-constitution", "manual",
     "You type it once per project, with the principles you want (README: “Create principles focused on code quality, testing, and maintainability.”).",
     "Fills the constitution template, bumps its semantic version and writes .specify/memory/constitution.md. A scope guard stops it from doing feature work: such requests become Next Actions that name /speckit-specify without invoking it.",
     [CMD + "constitution.md", SK + "templates/constitution-template.md"],
     hook="Git extension (opt-in): before_constitution runs speckit.git.initialize (mandatory) to init the repo; after_constitution can auto-commit (optional).")
node("s_specify", "speckit", "/speckit-specify", "manual",
     "You type it with the feature description. The text after the command is the description.",
     "Writes specs/NNN-<short-name>/spec.md and .specify/feature.json, then checks the spec against checklists/requirements.md (up to 3 fix passes). WHAT and WHY only, no stack. At most 3 [NEEDS CLARIFICATION] markers, asked as option tables.",
     [CMD + "specify.md", SK + "templates/spec-template.md"],
     hook="Git extension (opt-in): before_specify runs speckit.git.feature (mandatory), which creates and switches to the feature branch; after_specify can auto-commit (optional).")
node("s_clarify", "speckit", "/speckit-clarify", "manual",
     "You type it after /speckit-specify. An optional quality gate, recommended before /speckit-plan; nothing warns you if you go straight to plan.",
     "Scans the spec against a fixed taxonomy and asks up to 5 questions, one at a time. Each answer goes into a ## Clarifications section (“Q: … → A: …”) and into the section it changes, saved after every answer. Re-checks checklists/requirements.md.",
     [CMD + "clarify.md"], hook=SK_COMMIT_HOOK)
node("s_checklist", "speckit", "/speckit-checklist (optional)", "manual",
     "You type it with a domain (ux, api, security…), whenever the spec or plan is worth checking.",
     "Writes checklists/<domain>.md: “Unit Tests for English” that check the requirements are complete, clear and consistent, not that the code works. The reviewer ticks them; the command never does.",
     [CMD + "checklist.md", SK + "templates/checklist-template.md"], hook=SK_COMMIT_HOOK)
node("s_plan", "speckit", "/speckit-plan", "manual",
     "You type it with your stack and constraints (README: “Use Vite with vanilla JavaScript…”).",
     "Fills plan.md (technical context, constitution check, structure), then Phase 0 research.md (decision, rationale, alternatives) and Phase 1 data-model.md, contracts/ and quickstart.md. Errors on an unjustified constitution violation.",
     [CMD + "plan.md", SK + "templates/plan-template.md"], hook=SK_COMMIT_HOOK)
node("s_research", "speckit", "Research agents", "sub",
     "Phase 0 of /speckit-plan: “Generate and dispatch research agents”, one task per unknown or technology choice. The template names no subagent mechanism, so the agent may do the research inline.",
     "Findings are consolidated into research.md as Decision / Rationale / Alternatives considered.",
     [CMD + "plan.md"])
node("s_tasks", "speckit", "/speckit-tasks", "manual",
     "You type it after /speckit-plan.",
     "Writes tasks.md: setup, foundational, then one phase per user story in priority order, polish last. Each task is a checkbox with an ID, [P] if parallel, its story and file paths.",
     [CMD + "tasks.md", SK + "templates/tasks-template.md"], hook=SK_COMMIT_HOOK)
node("s_analyze", "speckit", "/speckit-analyze", "manual",
     "You type it after /speckit-tasks, before /speckit-implement. Optional.",
     "Read-only: checks spec, plan and tasks for duplication, ambiguity, gaps, inconsistency and constitution conflicts, and reports them by severity. Any constitution conflict is CRITICAL. It offers fixes but applies none.",
     [CMD + "analyze.md"], hook=SK_COMMIT_HOOK)
node("s_implement", "speckit", "/speckit-implement", "manual",
     "You type it once tasks.md exists, and again after each converge that appends tasks.",
     "Gates on checklists (asks before going on if any item is unchecked), then runs tasks.md phase by phase, test tasks first where the spec asked for tests, and marks each task [X]. Ends with a status summary.",
     [CMD + "implement.md"], hook=SK_COMMIT_HOOK)
node("s_converge", "speckit", "/speckit-converge", "manual",
     "You type it after /speckit-implement.",
     "Checks the code against spec, plan, tasks and constitution; a checked box doesn't count as evidence. Gaps (missing, partial, contradicts, unrequested) are appended to tasks.md as a new Phase N: Convergence. Nothing left: it reports Converged and leaves tasks.md untouched.",
     [CMD + "converge.md"])
node("s_nopr", "speckit", "PR not in core", "outcome",
     "On Converged, converge recommends “proceeding to review / opening a PR”. No core command does either.",
     "You review, open the PR and merge yourself.",
     [CMD + "converge.md"],
     note="Spec Kit ends at code that matches the spec. No core command reviews, pushes, opens a PR or merges, and the git extension stops at branches and local commits. The one GitHub-facing piece is the opt-in github extension, which turns tasks.md into issues.")

KIND.update({k: "command" for k in ("s_init", "s_constitution", "s_specify", "s_clarify", "s_checklist",
                                    "s_plan", "s_tasks", "s_analyze", "s_implement", "s_converge")})
KIND["s_git"] = "hook"

COLUMNS["speckit"] = {
    "start": [["s_init", "s_git"]],
    "shape": [["s_constitution"], ["s_specify"], ["s_clarify"]],
    "plan": [["s_plan", "s_research"], ["s_tasks", "s_checklist"], ["s_analyze"]],
    "build": [["s_implement", "s_converge"]],
    "review": [],
    "ship": [["s_nopr"]],
    "merge": [],
    "wrapup": [],
}

edge("s_init", "s_constitution", "you", "you type /speckit-constitution", q=(SK_README, "Create a constitution once per project and repeat the remaining steps for each feature."))
edge("s_init", "s_git", "you", "specify extension add git", True, (GITR, "specify extension add git"))
edge("s_constitution", "s_specify", "you", "you type /speckit-specify", q=(CMD + "constitution.md", "suggest the appropriate follow-up Spec Kit command, such as `__SPECKIT_COMMAND_SPECIFY__`, without invoking it."))
edge("s_specify", "s_git", "call", "before_specify (mandatory)", True, (CMD + "specify.md", "If a `before_specify` hook ran successfully in the Pre-Execution Checks above, it will have created/switched to a git branch"))
edge("s_specify", "s_clarify", "you", "you type /speckit-clarify", True, (CMD + "specify.md", "Readiness for the next phase (`__SPECKIT_COMMAND_CLARIFY__` or `__SPECKIT_COMMAND_PLAN__`)"))
edge("s_specify", "s_plan", "you", "you type /speckit-plan", q=(SK_README, "/speckit-plan Use Vite with vanilla JavaScript."))
edge("s_clarify", "s_plan", "you", "you type /speckit-plan", q=(CMD + "clarify.md", "recommend whether to proceed to `__SPECKIT_COMMAND_PLAN__` or run `__SPECKIT_COMMAND_CLARIFY__` again later post-plan."))
edge("s_plan", "s_research", "spawn", "Phase 0", True, (CMD + "plan.md", "Generate and dispatch research agents"))
edge("s_plan", "s_tasks", "you", "you type /speckit-tasks", q=(CMD + "tasks.md", "**Required**: plan.md (tech stack, libraries, structure), spec.md (user stories with priorities)"))
edge("s_plan", "s_checklist", "you", "you type /speckit-checklist", True, (CMD + "checklist.md", "Generate a custom checklist for the current feature based on user requirements."))
edge("s_tasks", "s_analyze", "you", "you type /speckit-analyze", True, (CMD + "analyze.md", "This command MUST run only after `__SPECKIT_COMMAND_TASKS__` has successfully produced a complete `tasks.md`."))
edge("s_tasks", "s_implement", "you", "you type /speckit-implement", q=(CMD + "implement.md", "This command assumes a complete task breakdown exists in tasks.md."))
edge("s_analyze", "s_implement", "you", "you type /speckit-implement", q=(CMD + "analyze.md", "If CRITICAL issues exist: Recommend resolving before `__SPECKIT_COMMAND_IMPLEMENT__`"))
edge("s_implement", "s_converge", "you", "you type /speckit-converge", q=(CMD + "converge.md", "This command MUST run only after `__SPECKIT_COMMAND_IMPLEMENT__` has run on the current `tasks.md`"))
edge("s_converge", "s_implement", "you", "until converged", q=(CMD + "converge.md", "recommend running `__SPECKIT_COMMAND_IMPLEMENT__` to complete them"))
edge("s_converge", "s_nopr", "you", "on Converged", q=(CMD + "converge.md", "On `converged`: recommend proceeding to review / opening a PR."))

artifact("s_a_constitution", "speckit", ".specify/memory/constitution.md", "other", "repo",
         writers=["s_constitution"],
         readers=["s_specify", "s_clarify", "s_checklist", "s_plan", "s_tasks", "s_analyze", "s_implement", "s_converge"],
         what="Versioned project principles. Plan gates on them; analyze and converge treat a MUST violation as CRITICAL.",
         q=[(CMD + "constitution.md", "Write only `.specify/memory/constitution.md`"),
            (CMD + "analyze.md", "The project constitution (`/memory/constitution.md`) is **non-negotiable** within this analysis scope.")])
artifact("s_a_spec", "speckit", "spec.md", "intent", "repo",
         writers=["s_specify", "s_clarify"],
         readers=["s_checklist", "s_plan", "s_tasks", "s_analyze", "s_converge"],
         what="User stories, functional requirements (FR-###), success criteria (SC-###), assumptions. Clarify adds a ## Clarifications section with one “Q: … → A: …” line per answer, dated by session.",
         q=[(CMD + "specify.md", "Write `TEMPLATE_CONTENT` to `SPECIFY_FEATURE_DIRECTORY/spec.md` as the starting point."),
            (CMD + "clarify.md", "Append a bullet line immediately after acceptance: `- Q: <question> → A: <final answer>`.")])
artifact("s_a_checklists", "speckit", "checklists/", "review", "repo",
         writers=["s_specify", "s_clarify", "s_checklist"],
         readers=["s_implement"],
         what="requirements.md (spec quality, kept by specify and clarify) plus one file per domain from /speckit-checklist. Implement stops and asks if any item is unchecked.",
         q=[(CMD + "checklist.md", "Create `FEATURE_DIR/checklists/` directory if it doesn't exist"),
            (CMD + "implement.md", "Treat checklist markers as a read-only gate")])
artifact("s_a_plan", "speckit", "plan.md + data-model.md + contracts/ + quickstart.md", "plan", "repo",
         writers=["s_plan"],
         readers=["s_tasks", "s_analyze", "s_implement", "s_converge"],
         what="Technical context, constitution check, project structure; entities, interface contracts and a runnable validation guide.",
         q=[(CMD + "plan.md", "**Output**: data-model.md, /contracts/*, quickstart.md"),
            (CMD + "implement.md", "**REQUIRED**: Read plan.md for tech stack, architecture, and file structure")])
artifact("s_a_research", "speckit", "research.md", "decisions", "repo",
         writers=["s_plan", "s_research"],
         readers=["s_tasks", "s_implement"],
         what="One entry per open question or technology choice: Decision, Rationale, Alternatives considered.",
         q=[(CMD + "plan.md", "Alternatives considered: [what else evaluated]"),
            (CMD + "tasks.md", "If research.md exists: Extract decisions for setup tasks")])
artifact("s_a_tasks", "speckit", "tasks.md", "plan", "repo",
         writers=["s_tasks", "s_implement", "s_converge"],
         readers=["s_analyze", "s_implement", "s_converge"],
         what="Checkbox tasks by phase and user story. Implement ticks them [X]; converge only appends a new Phase N: Convergence and never rewrites earlier tasks.",
         q=[(CMD + "implement.md", "For completed tasks, make sure to mark the task off as [X] in the tasks file."),
            (CMD + "converge.md", "The command's **only** write is appending a new")])
artifact("s_a_feature", "speckit", ".specify/feature.json", "other", "outside",
         writers=["s_specify"],
         readers=["s_clarify", "s_checklist", "s_plan", "s_tasks", "s_analyze", "s_implement", "s_converge"],
         what="Points at the active feature directory, so later commands find it without relying on the branch name. Gitignored by .specify/.gitignore.",
         q=[(CMD + "specify.md", "to locate the feature directory without relying on git branch name conventions"),
            (SK_IGNORE, "Rewritten every time you")])
artifact("s_a_branch", "speckit", "Feature branch (NNN-short-name)", "other", "repo",
         writers=["s_git"],
         readers=[],
         what="Created by the git extension's before_specify hook. Its name is independent of the spec directory name, and no core command reads it: the branch /speckit-plan reports is the feature identifier, which falls back to the spec directory name.",
         q=[(GITF, "Create and switch to a new git feature branch for the given specification."),
            (CMD + "specify.md", "The spec directory name and the git branch name are independent")])

loop("speckit", ["s_implement", "s_converge"], "↺ until converged",
     q=(SK_README, "Repeat implement and converge until convergence reports `Converged`."))

RUNS["speckit"] = [
    ("s_init", "Once: you run `specify init . --integration claude`. The /speckit-* skills land in .claude/skills/."),
    ("s_constitution", "Once per project: /speckit-constitution with your principles. It writes .specify/memory/constitution.md."),
    ("s_specify", "You type “/speckit-specify Let customers pay an invoice online by card”. With the git extension, a hook first creates the branch. It writes specs/001-invoice-card-payment/spec.md and asks at most 3 questions."),
    ("s_clarify", "You type /speckit-clarify. It asks up to 5 questions (which provider? partial payments?) and records each answer under ## Clarifications."),
    ("s_plan", "You type “/speckit-plan” with your stack. It writes plan.md, research.md, data-model.md, contracts/ and quickstart.md."),
    ("s_tasks", "You type /speckit-tasks. tasks.md lists setup, foundational work, then a phase per user story: pay by card, invoice marked paid."),
    ("s_analyze", "You type /speckit-analyze. It reports gaps across spec, plan and tasks and changes nothing."),
    ("s_implement", "You type /speckit-implement. It works through tasks.md phase by phase and ticks each task [X]."),
    ("s_converge", "You type /speckit-converge. It finds, say, the webhook signature never checked and appends a Phase N: Convergence task. You run implement and converge again until it reports Converged."),
    ("s_nopr", "It recommends review and a PR. You open the PR yourself."),
]

UNIQUE["speckit"] = [
    ("The constitution outranks the spec", "Principles live in one versioned file every command reads. Analyze and converge treat a conflict with a MUST principle as CRITICAL; the fix goes in the spec, plan or tasks, not the principle.",
     (CMD + "analyze.md", "Constitution conflicts are automatically CRITICAL")),
    ("Checklists test the requirements, not the code", "/speckit-checklist writes “Unit Tests for English”: is each requirement complete, clear, consistent? A reviewer ticks them, and implement waits until they're ticked or you say go.",
     (CMD + "checklist.md", "If your spec is code written in English, the checklist is its unit test suite.")),
    ("Converge: checked boxes aren't evidence", "After implement, converge re-reads spec, plan and tasks against the code and appends what is still missing as new tasks. You loop until it reports Converged.",
     (CMD + "converge.md", "completion claims are not evidence")),
    ("Questions are capped", "Specify leaves at most 3 open questions and guesses the rest as written assumptions; clarify asks at most 5 per run.",
     (CMD + "specify.md", "Maximum 3 [NEEDS CLARIFICATION] markers total")),
    ("The feature is a folder, not a branch", "Commands find the feature through .specify/feature.json. Branches come only from the opt-in git extension, and their names needn't match.",
     (CMD + "specify.md", "The spec directory name and the git branch name are independent")),
    ("Installed by a CLI, rendered per agent", "specify init writes each command template out in the form your coding agent uses, and specify integration switch moves a project to another agent. The process stays the same; only how you invoke a step changes: /speckit-specify in Claude Code or Copilot, $speckit-specify in Codex.",
     (SK + "docs/integrations/cli.md", "The steps are the same across integrations, but their spelling depends on the agent and its installed mode:")),
]

# ================= BMAD Method =================

# ---------------- BMAD Method ----------------
BM = "bmad_BMAD-METHOD/"
REPOS["bmad"] = {"name": "BMad Method", "author": "BMad Code", "repo": "bmad-code-org/BMAD-METHOD", "prefix": BM,
                 "model": "Personas and tickets, a fresh chat between handoffs",
                 "summary": "Read at v7.1.0, a ground-up rebuild of the v6 method. You talk to personas, each a skill with a menu, and each one ends by recommending which to open next, in a fresh chat. Mary, John, Sally and Winston write their documents through one shared engine; Sofia turns them into epic and story tickets; bmad-build, owned by the developer persona Amelia, takes one story from plan to a local commit, with subagents implementing and reviewing. A single bounded story can skip straight to bmad-build.",
                 "default_on": False}

_SK = BM + "skills/"
_CT, _MT = _SK + "core-tools/", _SK + "method/"
BROUTER, BHELP, BROUTE = _CT + "bmad/SKILL.md", _CT + "bmad/references/help.md", _MT + "bmod-method/help/routing.toml"
BFAC, BFIN, BFACC = _CT + "bmad-facilitate/SKILL.md", _CT + "bmad-facilitate/references/finalize.md", _CT + "bmad-facilitate/customize.toml"
BPO = _MT + "bmad-agent-po/"
BB = _MT + "bmad-build/"
BRETRO = _MT + "bmad-retrospective/"
BTPL = _MT + "bmod-method/doc-templates/"

node("b_router", "bmad", "bmad (the BMad Agent)", "manual",
     "You type /bmad (or “hey bmad”) with the intent. Its description says to load it first whenever you address BMad.",
     "Reads every installed module's routing and recommends one next skill with a reason. One bounded story goes straight to bmad-build; larger work goes to a persona. For a heavy session it suggests a fresh chat instead of launching the skill itself.",
     [BROUTER, BHELP, BROUTE])
node("b_mary", "bmad", "Mary · analyst", "manual",
     "You open a fresh chat and ask for Mary (bmad-agent-analyst). Optional: the routing names her only as an alternative for initiative- and program-sized work.",
     "A persona hub, not a workflow: a menu (brainstorm, research, project context) plus the documents she owns. A brief or business case is written through the shared bmad-facilitate engine; research runs in bmad-deep-recon.",
     [_MT + "bmad-agent-analyst/SKILL.md", _MT + "bmad-agent-analyst/customize.toml"])
node("b_john", "bmad", "John · PM (PRD)", "manual",
     "You ask for John (bmad-agent-pm) in a fresh chat. The routing recommends him for an epic (prd-epic) or an initiative (prd).",
     "A persona hub: he offers the PRD template that fits the altitude and hands the writing to bmad-facilitate. The PRD lands in its own run folder.",
     [_MT + "bmad-agent-pm/SKILL.md", BTPL + "template-prd.md"])
node("b_facilitate", "bmad", "bmad-facilitate (shared engine)", "chained",
     "Called by Mary, John, Sally and Winston, which pass their persona, the intent and the fitting templates. Its description: “Use when invoked by skill name only”.",
     "Coaches one document from a template (freeform, step-by-step or fast), writes it to its own run folder, reviews it at Finalize, then asks bmad in a subagent what comes next. You get a recommendation and a reminder to start a fresh chat.",
     [BFAC, BFIN])
node("b_spec", "bmad", "Sofia · SPEC (sizing)", "manual",
     "You ask Sofia (bmad-agent-po) in a fresh chat, with a PRD, brief, notes or a bare idea. SPEC is a menu item of her persona.",
     "Sizes the work by blast radius: Standalone (one story ticket), Epic, Initiative or Program. Distills the input into a container ticket with R<n> requirements and Done when, logged in .memlog.md. She never runs John, Sally or Winston inline: open product or UX questions mean a fresh chat with them.",
     [BPO + "SKILL.md", BPO + "workflow.md", BPO + "references/spec.md"],
     note="SKILL.md is a stub that renders workflow.md; the menu item's content is in references/spec.md.")
node("b_sally", "bmad", "Sally · UX (optional)", "manual",
     "Sofia offers her, unprompted, in a fresh chat when a UI-bearing epic has no UX docs. You can also ask for her directly.",
     "A persona hub for UX: writes ux-epic (DESIGN.md, EXPERIENCE.md, mockups) through bmad-facilitate. Stories then cite those files.",
     [_MT + "bmad-agent-ux-designer/SKILL.md", BTPL + "template-ux-epic.md"])
node("b_winston", "bmad", "Winston · architect (optional)", "manual",
     "Sofia offers him in a fresh chat when an epic has shared contracts, schemas or migrations and no architecture doc.",
     "A persona hub for architecture: writes arch-epic (contracts, schemas, state flows) against live code through bmad-facilitate.",
     [_MT + "bmad-agent-architect/SKILL.md", BTPL + "template-arch-epic.md"])
node("b_tickets", "bmad", "Sofia · TICKETS (stories)", "manual",
     "SPEC offers to slice once the container is ready, or you come back to Sofia after Sally or Winston. TICKETS is her slicing menu item.",
     "Drafts tickets.toml in build order (typically 1–3 chunky journey stories, never layers), then writes a Refined Story per entry: Given/When/Then criteria and references to the UX and architecture files. You approve each story; she commits locally and invites a fresh chat for bmad-build.",
     [BPO + "SKILL.md", BPO + "references/slice.md", BPO + "references/ticket.md"])
node("b_build", "bmad", "bmad-build (Amelia)", "manual",
     "You type /bmad-build with a story ref (“build story 1.2”) in a fresh chat, or with no argument to take the next ready story. The router can start it too, and its description lets the agent pick it up.",
     "A rendered workflow: SKILL.md runs render_skill.py, which prints workflow.md with your customize.toml applied, then the step files one at a time. Shown here as its stages.",
     [BB + "SKILL.md", BB + "workflow.md", BB + "customize.toml"])
node("b_s_clarify", "bmad", "Clarify and route", "chained",
     "Step 1, opened by workflow.md.",
     "Resolves the ticket with tickets.py find and reads it in full, without re-reading its sources. HALTs on a dirty tree or a mismatched branch, and on more than one shippable goal (split-off goals go to deferred-work.md). Sets the plan path beside the story.",
     [BB + "step-01-clarify-and-route.md"])
node("b_s_plan", "bmad", "Plan + oneshot/full gate", "chained",
     "Step 2.",
     "Subagents investigate the code; the plan gets a Code Map, tasks, Given/When/Then criteria and a risk score. The gate comes after investigation and scoring, before the full plan is written: an estimate of 100 lines or fewer is oneshot (a minimal plan, built inline, no checkpoint); more is full. Open questions HALT for your answers.",
     [BB + "step-02-plan.md", BB + "plan-template.md"])
node("b_s_approve", "bmad", "You approve the plan", "manual",
     "Checkpoint 1, full route only: approve and continue, approve and stop (a fresh session resumes at implementation), or review the plan first.",
     "On approval the plan goes to ready-for-dev and its <frozen-after-approval> block (intent, boundaries, I/O matrix) is locked. Only you can change it.",
     [BB + "step-02-plan.md"])
node("b_s_oneshot", "bmad", "Oneshot: implement, review, present", "chained",
     "Step 2's gate, when the estimate is 100 lines or fewer. A separate step file; steps 3–5 are full-route only.",
     "The main session builds the change from the plan itself, with no approval checkpoint and no implementer subagent, and runs the plan's Verification commands. It still launches the review lenses (quick by default) and triages each finding as patch, HALT or defer; there is no intent_gap or bad_plan loopback. Then it sets the plan to built, commits locally and offers a PR in one line.",
     [BB + "step-oneshot.md"])
node("b_s_impl", "bmad", "Implement (subagent)", "sub",
     "Step 3 launches a subagent with no prior conversation context. The plan is its sole source of truth.",
     "The parent records the baseline commit first. The subagent implements and reports how it verified the change. The parent writes the diff to a file, reads it, runs the plan's Verification commands and checks that every I/O matrix row has a test that ran. No push.",
     [BB + "step-03-implement.md", BB + "customize.toml"])
node("b_s_review", "bmad", "Review lenses (subagents)", "sub",
     "Step 4 launches every lens at once, each a context-free subagent reading the diff file. Default review is quick (one lens); thorough runs Blind Hunter, Edge Case Hunter, Verification Gap and Intent Alignment.",
     "The parent ignores reviewer severities, verifies each finding (verification-gap findings arrive pre-verified) and logs a verdict for every one in the Review Triage Log. It groups by root cause and routes: intent_gap → you and the plan, bad_plan → amend the plan and re-implement, patch → the same implementer fixes it, defer → deferred-work.md. More than 5 loopbacks HALTs.",
     [BB + "step-04-review.md", BB + "review-prompts/edge-case-hunter.md", BB + "review-prompts/verification-gap.md"])
node("b_s_present", "bmad", "Present + local commit", "chained",
     "Step 5.",
     "Ticks the tasks, sets the plan to built, makes a local commit with a conventional message and prints a one- or two-sentence summary. Never pushes. Offers in one line: open a PR, run bmad-walkthrough, or make another change.",
     [BB + "step-05-present.md", _MT + "bmad-agent-dev/references/build.md"])
node("b_pr", "bmad", "PR offered only", "outcome",
     "The chain ends at a local commit. A PR opens only if you take the offer; it pushes first if needed.",
     "No BMad file specifies a PR title or body. The plan file, with its frozen intent and Review Triage Log, is the record a reviewer can read, and bmad-walkthrough can guide a human review of the PR.",
     [BB + "step-05-present.md", _MT + "bmad-walkthrough/SKILL.md"])
node("b_done", "bmad", "You mark done (Sofia)", "manual",
     "You tell Sofia the story is accepted. The build stops at built. Sofia sets done only when you say so; an unattended run's orchestrator is the one other writer.",
     "Sofia runs tickets.py mark <ref> done, which writes the status into the plan file, and commits. Then she offers the next ready story in a fresh chat.",
     [BPO + "SKILL.md", BPO + "references/board.md"])
node("b_retro", "bmad", "bmad-retrospective", "manual",
     "You run it once every story in the epic is built, done or dropped. Sofia offers it before she closes an epic that has no retrospective.",
     "Reads the evidence the epic left (epic file, stories, plans, commits), runs bmad-review over the whole epic diff with weight on the seams between tickets, and renders a verdict: accepted, accepted-with-open-items or rejected. Every finding needs a source. It changes no status.",
     [BRETRO + "SKILL.md", BRETRO + "workflow.md", BRETRO + "references/retro-document.md"])
node("b_close", "bmad", "Sofia closes the epic", "manual",
     "You ask Sofia to close it after the retro. Closing every child does not close the parent.",
     "Runs the closure check against the epic's Requirements and Done when, and sets the epic done only on your confirmation.",
     [BPO + "SKILL.md", BPO + "references/board.md", BPO + "customize.toml"])

KIND.update({"b_s_clarify": "step", "b_s_plan": "step", "b_s_approve": "step", "b_s_impl": "agent",
             "b_s_review": "agent", "b_s_present": "step", "b_s_oneshot": "step"})

COLUMNS["bmad"] = {
    "start": [["b_router"]],
    "shape": [["b_mary"], ["b_john", "b_facilitate"], ["b_spec"], ["b_sally", "b_winston"]],
    "plan": [["b_tickets"], ["b_build"], ["b_s_clarify"], ["b_s_plan"], ["b_s_approve"]],
    "build": [["b_s_impl"]],
    "review": [["b_s_review"]],
    "ship": [["b_s_present"], ["b_pr"]],
    "merge": [["b_done"]],
    "wrapup": [["b_retro"], ["b_close"]],
}

# Outer flow: every persona handoff is a fresh chat you start.
edge("b_router", "b_build", "call", "fast lane: one bounded story", True, (BHELP, "When **one skill is clearly the sole match** and concrete inputs are present, briefly name the match and run it"))
edge("b_router", "b_spec", "you", "or a backlog ticket first", True, (BROUTE, 'alt = ["bmad-agent-po (backlog/)"]'))
edge("b_router", "b_mary", "you", "fresh chat", True, (BHELP, "suggest running it in a fresh context or offer to run it here without silently launching a downstream skill"))
edge("b_router", "b_john", "you", "epic or initiative: fresh chat", True, (BROUTE, 'recommend = "bmad-agent-pm (prd)"'))
edge("b_mary", "b_john", "you", "fresh chat", True, (BFIN, "remind the user to start a fresh chat (or compact) and ask `bmad` what comes next."))
edge("b_john", "b_spec", "you", "fresh chat: Sofia distills the PRD", q=(BPO + "references/spec.md", "Turns any intent input (PRD, BRD, charter, brief, UX, transcript, `intent.md`, or notes) into a concise container ticket"))
for p, f in (("b_mary", "bmad-agent-analyst"), ("b_john", "bmad-agent-pm"), ("b_winston", "bmad-agent-architect")):
    edge(p, "b_facilitate", "call", "writes the doc", q=(_MT + f + "/SKILL.md", "all run in the `bmad-facilitate` skill."))
edge("b_sally", "b_facilitate", "call", "writes the doc", q=(_MT + "bmad-agent-ux-designer/SKILL.md", "Create, update, and validate all run in `bmad-facilitate`."))
edge("b_spec", "b_sally", "you", "UI epic without UX: fresh chat", True, (BPO + "references/slice.md", "unpromptedly offer a **fresh chat with Sally (`bmad-agent-ux-designer`, `ux-epic`)**"))
edge("b_spec", "b_winston", "you", "shared contracts: fresh chat", True, (BPO + "references/slice.md", "unpromptedly offer a **fresh chat with Winston (`bmad-agent-architect`, `arch-epic`)**"))
edge("b_spec", "b_tickets", "call", "offers to slice", q=(BPO + "references/spec.md", "When ready, offer to slice (or re-slice stale children) per `slice.md`."))
edge("b_sally", "b_tickets", "you", "back to Sofia", True, (BROUTE, "Fresh chat per specialist: Sofia never runs John/Sally/Winston inline."))
edge("b_winston", "b_tickets", "you", "back to Sofia", True)
edge("b_tickets", "b_build", "you", "fresh chat per story", q=(BPO + "references/slice.md", "inviting the user to start a fresh chat for `bmad-build`."))

# Inside bmad-build: one step file at a time.
edge("b_build", "b_s_clarify", "step", "step 1", q=(BB + "workflow.md", 'Read fully and follow: `{{ rendered("step-01-clarify-and-route.md") }}` to begin the workflow.'))
edge("b_s_clarify", "b_s_plan", "step", "step 2", q=(BB + "step-01-clarify-and-route.md", 'Read fully and follow `{{ rendered("step-02-plan.md") }}`'))
edge("b_s_plan", "b_s_approve", "step", "full: over 100 lines", q=(BB + "customize.toml", "100 lines or fewer: oneshot. Otherwise: full."))
edge("b_s_plan", "b_s_oneshot", "step", "oneshot: 100 lines or fewer", True, (BB + "step-oneshot.md", "You reach this step from step 2, or from step 1 when resuming a plan whose `route` is `oneshot`."))
edge("b_s_oneshot", "b_pr", "you", "you take the PR offer", True, (BB + "step-oneshot.md", "create a PR (push first if needed) when git and a remote exist"))
edge("b_s_approve", "b_s_impl", "spawn", "context-free subagent", q=(BB + "customize.toml", "Launch a subagent with no prior conversation context, with this prompt:"))
edge("b_s_impl", "b_s_review", "spawn", "lenses in parallel", q=(BB + "step-04-review.md", "launch every active lens before handling any lens's result."))
edge("b_s_review", "b_s_plan", "step", "intent_gap: you resolve, replan", True, (BB + "step-04-review.md", "Root cause is inside `<frozen-after-approval>`. Revert code changes. Loop back to the human to resolve."))
edge("b_s_review", "b_s_impl", "step", "bad_plan: amend plan, re-derive code", True, (BB + "step-04-review.md", "Read the `## Plan Change Log` in `{plan_file}` and strictly respect all logged constraints"))
edge("b_s_review", "b_s_present", "step", "step 5", q=(BB + "step-04-review.md", 'Read fully and follow `{{ rendered("step-05-present.md") }}`'))
edge("b_s_present", "b_pr", "you", "you take the PR offer", True, (BB + "step-05-present.md", "create a pull request (and push first if needed)"))
edge("b_pr", "b_done", "you", "you tell Sofia", q=(BPO + "references/board.md", "Sofia sets `done`, `dropped`, or an assignee only when the user says so"))
edge("b_done", "b_build", "you", "next story: fresh chat", True, (BPO + "references/board.md", "Recommend starting a **fresh chat** when handing off to `bmad-build` or `bmad-build-auto`."))
edge("b_done", "b_retro", "you", "all stories finished", q=(BROUTE, 'when = "All epic stories built, done, or dropped"'))
edge("b_retro", "b_close", "you", "you ask Sofia to close", q=(BRETRO + "workflow.md", "Closing the epic is Sofia's (`bmad-agent-po`), confirmed by the user."))

RUNS["bmad"] = [
    ("b_router", "You type “/bmad let customers pay an invoice online by card”. It reads the installed routing: one capability, several stories, so an epic. It recommends John in a fresh chat."),
    ("b_john", "In a fresh chat you ask John. He offers the prd-epic template."),
    ("b_facilitate", "bmad-facilitate coaches the PRD with you, writes it to its run folder, reviews it, then asks bmad what comes next: Sofia, in a fresh chat."),
    ("b_spec", "Sofia's SPEC sizes it Epic and distills the PRD into epic-invoice-card-payments/ with R<n> requirements and Done when."),
    ("b_winston", "Payments and the webhook are shared contracts with no architecture doc, so Sofia offers Winston in a fresh chat. He writes arch-epic against the live code. (She offers Sally for the pay page too; here you skip her.)"),
    ("b_tickets", "Back with Sofia, TICKETS slices the epic into journeys: pay an invoice by card, then the invoice marked paid from the webhook."),
    ("b_build", "In a fresh chat you type /bmad-build with the first story. SKILL.md renders the workflow."),
    ("b_s_clarify", "Step 1 reads the story in full, checks the tree is clean and sets the plan path beside the story."),
    ("b_s_plan", "Step 2: subagents map the billing code. The estimate is over 100 lines, so the route is full. The plan gets a Code Map, tasks and an I/O matrix."),
    ("b_s_approve", "Checkpoint 1: you approve and continue. The intent block is now frozen."),
    ("b_s_impl", "Step 3: a context-free subagent implements from the plan alone and runs its Verification commands."),
    ("b_s_review", "Step 4: the quick lens reviews the diff. The parent verifies each finding and logs it; a patch goes back to the same implementer, a pre-existing bug goes to deferred-work.md."),
    ("b_s_present", "Step 5: the plan is set to built and the change is committed locally. Nothing is pushed."),
    ("b_pr", "It offers a PR in one line. You say yes; it pushes and opens one. No file sets the body."),
    ("b_done", "You tell Sofia the story is accepted; she marks it done. The webhook story runs the same loop in a new chat."),
    ("b_retro", "With both stories done, you run bmad-retrospective: it checks the whole epic's diff against Done when."),
    ("b_close", "You ask Sofia to close the epic."),
]

loop("bmad", ["b_build", "b_s_clarify", "b_s_plan", "b_s_approve", "b_s_oneshot", "b_s_impl", "b_s_review", "b_s_present", "b_done"], "× per story",
     q=(BROUTE, "Fresh chat per story covering every AC."))
loop("bmad", ["b_s_plan", "b_s_impl", "b_s_review"], "↺ review loopback (max 5)",
     q=(BB + "step-04-review.md", "If it exceeds 5, HALT and escalate to the human."))

# Artifacts. Planning output lives under _bmad-output/ in the project; Sofia commits it, never pushes.
_OUT = (_CT + "bmad/assets/config.template.toml", 'output_folder = "{project-root}/_bmad-output"')
_RUN = (BFACC, 'output = "{output_folder}/{active_initiative}/{id}-{slug}"')
artifact("b_a_brief", "bmad", "Product brief (brief-<slug>/)", "intent", "repo", ["b_mary", "b_facilitate"], ["b_john", "b_spec"],
         "Why to build it, in a page or two. One run folder per document.",
         [(BTPL + "template-brief.md", "Why to build a product, or pitching it, in a page or two."), _RUN, _OUT])
artifact("b_a_prd", "bmad", "PRD (prd-<slug>/ or prd-epic-<slug>/)", "intent", "repo", ["b_john", "b_facilitate"], ["b_spec", "b_tickets"],
         "Outcomes, guardrails and the epic map, or one epic's journeys and FRs. Sofia distills it into the container ticket; bmad-build doesn't re-read a ticket's sources.",
         [(BB + "step-01-clarify-and-route.md", "**PRD** (`prd-*/prd-*.md`) — product requirements and success criteria"), _RUN])
artifact("b_a_ux", "bmad", "UX docs (ux-epic-<slug>/: DESIGN.md, EXPERIENCE.md)", "intent", "repo", ["b_sally", "b_facilitate"], ["b_tickets", "b_s_plan", "b_s_impl"],
         "Screens, flows, states and mockups. Stories cite them; the plan lists them in context: so the implementer reads them directly.",
         [(BB + "step-01-clarify-and-route.md", "**UX/Design** (`ux-*/`, such as `ux-system-*`, `ux-epic-*`, `ux-quick-*`, with `DESIGN.md`, `EXPERIENCE.md`, and mockups)"),
          (BB + "step-02-plan.md", "List any governing UX or architecture contract files the implementer needs to read directly")])
artifact("b_a_arch", "bmad", "Architecture doc (arch-epic-<slug>/)", "decisions", "repo", ["b_winston", "b_facilitate"], ["b_tickets", "b_s_plan", "b_s_impl"],
         "Contracts, schemas, migrations and state flows against live code, with AD-n decisions.",
         [(BB + "step-01-clarify-and-route.md", "**Architecture** (`arch-*/`, such as `arch-spine-*` and `arch-epic-*` with `contract.yaml`, or `architecture-*/`) — technical design decisions and constraints"), _RUN])
artifact("b_a_container", "bmad", "Container ticket (epic-<slug>.md / initiative-<slug>.md)", "intent", "repo", ["b_spec"], ["b_tickets", "b_s_clarify", "b_retro", "b_close"],
         "Requirements (R<n>), Constraints, Done when, Boundaries. Derived from .memlog.md; can be published to a tracker.",
         [(BPO + "references/spec.md", "Turns any intent input (PRD, BRD, charter, brief, UX, transcript, `intent.md`, or notes) into a concise container ticket"),
          (BPO + "references/board.md", "Commit changed files on the current branch when `output_folder` is in a git repo; never push.")])
artifact("b_a_story", "bmad", "Story files (tickets/story-<slug>.md)", "plan", "repo", ["b_tickets", "b_spec"], ["b_s_clarify", "b_retro"],
         "A Refined Story: a verification contract with Given/When/Then criteria pointing back to the epic. bmad-build never writes to its own story; it may leave a one-line note on a later ticket of the same epic.",
         [(BPO + "workflow.md", "story-shoppers-build-a-cart.md      # pulled or Refined Story; id in frontmatter"),
          (BB + "step-01-clarify-and-route.md", "Never write to a ticket file, and never run `pull` or `mark`.")])
artifact("b_a_plan", "bmad", "Build plan (story-<slug>-plan.md)", "plan", "repo", ["b_s_plan", "b_s_oneshot", "b_s_impl", "b_s_review", "b_s_present", "b_done"], ["b_s_oneshot", "b_s_impl", "b_s_review", "b_retro"],
         "Frozen intent, Code Map, tasks, Plan Change Log, Review Triage Log. Its status (draft → ready-for-dev → in-progress → in-review → built → done) is the story's status.",
         [(BPO + "workflow.md", "story-shoppers-build-a-cart-plan.md # Amelia's local build plan + status"),
          (BB + "plan-template.md", "status: draft # draft | ready-for-dev | in-progress | in-review | built | done | blocked | dropped")])
artifact("b_a_triage", "bmad", "Review Triage Log (in the plan)", "review", "repo", ["b_s_review"], ["b_retro"],
         "One row per reviewer finding: verdict, route and evidence, including the refutation of each false one.",
         [(BB + "plan-template.md", "Populated by step-04 on EVERY review pass, including loopbacks and blocked exits."),
          (BB + "step-04-review.md", "never drop, merge, or silently skip one.")])
artifact("b_a_deferred", "bmad", "deferred-work.md", "review", "repo", ["b_s_clarify", "b_s_review"], ["b_spec"],
         "Split-off goals and pre-existing issues the review found. You triage it and promote real work through Sofia.",
         [(BB + "step-04-review.md", "Append one new entry to `{{ initiative_folder }}/deferred-work.md`"),
          (_MT + "bmod-method/help/artifact-lifetime.md", "promote real work into `backlog/` or the next epic via Sofia")])
artifact("b_a_commit", "bmad", "Local commit", "other", "repo", ["b_s_present", "b_s_oneshot"], ["b_pr", "b_retro"],
         "Conventional message from the plan title. Never pushed by the build.",
         [(BB + "step-05-present.md", "create a local commit with a conventional message derived from the plan title."),
          (_MT + "bmad-agent-dev/references/build.md", "A local commit, never pushed, and the plan at `built`")])
artifact("b_a_retro", "bmad", "epic-<slug>-retrospective.md", "lessons", "repo", ["b_retro"], ["b_close", "b_retro"],
         "Sourced findings, action items, decision records and a machine-readable verdict. The next epic's retro checks whether its actions landed.",
         [(BRETRO + "references/retro-document.md", "It lives at `<epic folder>/epic-<slug>-retrospective.md`"),
          (BPO + "customize.toml", "For an epic with no `epic-<slug>-retrospective.md` in its folder, offer `bmad-retrospective` first.")])

UNIQUE["bmad"] = [
    ("The ticket is the spec", "Sofia distills the PRD, UX and architecture docs into the ticket. bmad-build reads the ticket and the files it references, not the sources behind it.",
     (BB + "step-01-clarify-and-route.md", "Do not re-read `sources:` (the ticket already distills them).")),
    ("Intent frozen at approval, loopbacks routed by cause", "Once you approve the plan, its intent block is read-only to the agent. A review finding rooted in that intent comes back to you; one rooted in the plan amends the plan and re-derives the code.",
     (BB + "step-02-plan.md", "everything inside `<frozen-after-approval>` is then locked and only the human can change it.")),
    ("Every finding verified, none dropped", "Reviewer subagents don't grade. The parent checks each claim in the code, writes a verdict per finding in the plan's Review Triage Log, and records why each false one is false.",
     (BB + "step-04-review.md", "Disregard any severity a reviewing subagent assigned — they lack the context to grade.")),
    ("A quota for the blind reviewer", "On a thorough review, which is not the default, the Blind Hunter sees only the diff and must find a minimum number of issues, scaled to the diff's size and capped at 10.",
     (BB + "customize.toml", "find at least N issues to fix or improve.")),
    ("Stops at a local commit", "bmad-build never pushes. A PR is an offer in one line, and no file shapes its body.",
     (BB + "step-05-present.md", "NEVER auto-push.")),
    ("A person says done", "The build ends at built and never writes done. You mark a story done through Sofia (an orchestrator can in unattended runs), and closing an epic always needs your confirmation.",
     (BPO + "references/board.md", "Sofia sets `done`, `dropped`, or an assignee only when the user says so")),
]

# Layout: Sofia's sizing and the specialists sit in Plan; bmad-build's own stages in Build.
COLUMNS["bmad"].update({
    "shape": [["b_mary"], ["b_john", "b_facilitate"]],
    "plan": [["b_spec"], ["b_sally", "b_winston"], ["b_tickets"]],
    "build": [["b_build"], ["b_s_clarify"], ["b_s_plan"], ["b_s_approve", "b_s_oneshot"], ["b_s_impl"]],
})

# ================= In their own words: Spec Kit and BMAD =================
# ---- In their own words: GitHub Spec Kit ----
# Den Delimarsky: co-creator, initial commit, led the repo Aug 2025–Jan 2026 (docs/overview/history.md).
# John Lam: co-conceived Spec Kit with Den (docs/overview/history.md); not quoted here.
# Manfred Riem: lead maintainer since 22 Jan 2026, global CODEOWNERS, top contributor by commits.
SOURCES.update({
    "sk_guide": dict(sys="speckit", title="The ONLY guide you'll need for GitHub Spec Kit", where="YouTube (Den)", date="2025-09", kind="video", yt="a9eR1xsfvHg", file="speckit/a9eR1xsfvHg.txt"),
    "sk_osf1": dict(sys="speckit", title="Open Source Friday with Spec-Kit", where="GitHub Open Source Friday", date="2026-05", kind="interview", yt="2IArMAhkJcE", file="speckit/2IArMAhkJcE.txt"),
    "sk_osf2": dict(sys="speckit", title="Open Source Friday: Spec Kit part 2", where="GitHub Open Source Friday", date="2026-10", kind="interview", yt="8hHCpNVLhmI", file="speckit/8hHCpNVLhmI.txt"),
    "sk_ghblog": dict(sys="speckit", title="Spec-driven development with AI: Get started with a new open source toolkit", where="The GitHub Blog", date="2025-09", kind="written", url="https://blog.github.com/ai-and-ml/generative-ai/spec-driven-development-with-ai-get-started-with-a-new-open-source-toolkit/", file="speckit/den_github_blog.txt"),
    "sk_denblog": dict(sys="speckit", title="What's The Deal With GitHub Spec Kit", where="den.dev", date="2025-10", kind="written", url="https://den.dev/blog/github-spec-kit/", file="speckit/den_blog_spec_kit.txt"),
})

QUOTES.update({
    "sk_intent": ("sk_ghblog", "We’re moving from “code is the source of truth” to “intent is the source of truth.”", None),
    "sk_detached": ("sk_guide", "The benefit of the spec here is that it is completely detached from the implementation.", 960),
    "sk_constitution": ("sk_guide", "the idea of the constitution is that it establishes a set of non-negotiable principles for your project.", 477),
    "sk_verify": ("sk_guide", "I really don't […] trust the LLM to do production software for you. Just check it. You have to verify it.", 1182),
    "sk_intern": ("sk_osf1", "it's a very capable intern and it's a very quick intern, but it's still an intern nonetheless. So the more specific you can be for a certain task, the better it will perform", 2963),
    "sk_preset": ("sk_osf1", "what you saw me do with the Constitution, you can still put it in there, too. But then it relies on you. […] the constitution template would then actually contain that requirement, and you couldn't get around it.", 1265),
    "sk_converge": ("sk_osf2", "there was something missing after implement and that was basically saying, \"Hey, implement implemented, but did it actually adhere to the spec?\"", 581),
    "sk_transient": ("sk_osf2", "if it does contain it, I would say please scrub it because I want to make sure that the repository stays, you know, clean in that regard cuz I used specs as uh, you know, uh, mostly transient in that sense.", 912),
    "sk_ensure": ("sk_ghblog", "The AI generates the artifacts; you ensure they’re right.", None),
    "sk_focused": ("sk_ghblog", "instead of reviewing thousand-line code dumps, you, the developer, review focused changes that solve specific problems.", None),
    "sk_underspec": ("sk_denblog", "The biggest problem with specifications in my experience is actually underspecification", None),
    "sk_tasks": ("sk_denblog", "the tasks are a reflection of what the LLM will build, so we need to ensure that it’s accurate and doesn’t introduce unexpected changes.", None),
})

VOICES["speckit"] = dict(who="Den Delimarsky & Manfred Riem", thesis="sk_intent", beliefs=[
    ("The spec holds the what and why, not the how", "sk_detached"),
    ("Non-negotiables go in a constitution", "sk_constitution"),
    ("The agent is a capable intern: be specific", "sk_intern"),
    ("Don't trust the output, verify it", "sk_verify"),
])

MEET[0][1]["speckit"] = "sk_ensure"
MEET[1][1]["speckit"] = "sk_preset"
MEET[2][1]["speckit"] = "sk_focused"

NODE_QUOTES.update({
    "s_constitution": ["sk_constitution"],
    "s_specify": ["sk_detached"],
    "s_clarify": ["sk_underspec"],
    "s_tasks": ["sk_tasks"],
    "s_converge": ["sk_converge"],
    "s_nopr": ["sk_transient"],
})

# ---- In their own words: BMAD Method (Brian Madison, creator; GitHub bmadcode) ----
# All quotes are Brian's own words from the BMad Code YouTube channel (machine captions).
# bm_heavy and bm_v7 are clips of "BMad Code Live Ep 5" (Cf19iCXTzII, co-host Tim Dickey); only Brian's lines are quoted.
SOURCES.update({
    "bm_loops": dict(sys="bmad", title="AI Loop Hype Is Real, But Master These 5 Fundamentals First", where="BMad Code (YouTube)", date="2026-07", kind="video", yt="g-ZfXarzEYg", file="bmad/g-ZfXarzEYg.txt"),
    "bm_teams": dict(sys="bmad", title="3 Things Successful AI-Native Engineering Teams Are Doing Differently", where="BMad Code (YouTube)", date="2026-11", kind="video", yt="cRT4eaQP52s", file="bmad/cRT4eaQP52s.txt"),
    "bm_job": dict(sys="bmad", title="The Engineer's Job Has Changed: What to Learn in 2027", where="BMad Code (YouTube)", date="2026-11", kind="video", yt="ruwj9hNDBcQ", file="bmad/ruwj9hNDBcQ.txt"),
    "bm_v7": dict(sys="bmad", title="Why BMad V7 Stops Writing Every Story Up Front", where="BMad Code Live Ep 5 (clip)", date="2026-10", kind="video", yt="LHQbLmKJWDs", file="bmad/LHQbLmKJWDs.txt"),
    "bm_heavy": dict(sys="bmad", title="Is BMad Too Heavy? I Answer the Critics", where="BMad Code Live Ep 5 (clip)", date="2026-10", kind="video", yt="ICoSNVMYV-I", file="bmad/ICoSNVMYV-I.txt"),
    "bm_live5": dict(sys="bmad", title="How Teams Run BMad at Scale", where="BMad Code Live Ep 5", date="2026-10", kind="podcast", yt="Cf19iCXTzII", file="bmad/Cf19iCXTzII.txt"),
})

QUOTES.update({
    "bm_judge": ("bm_loops", "Writing the spec takes judgment. Choosing the test takes judgment. Deciding whether the test represents what people actually need takes judgment. This is where you sit. You are the judge.", 776),
    "bm_responsibility": ("bm_loops", "automating the work doesn't transfer your responsibility, your creativity, or your ingenuity. Keep yourself in the loop where it matters.", 792),
    "bm_recognize": ("bm_loops", "The important part isn't whether an agent can produce a good result. We know it can, right? It's whether the system can reliably recognize a bad one.", 765),
    "bm_durable": ("bm_loops", "If a decision or a requirement matters, put it somewhere durable. Add it to a file.", 660),
    "bm_fresh": ("bm_loops", "Learn when to start fresh, when to go back to an early message and branch, and when you're carrying a bunch of context that no longer helps.", 576),
    "bm_control": ("bm_job", "Those are the things that matter now because that's where we still maintain control with the AI is those big picture decisions.", 351),
    "bm_partner": ("bm_teams", "starts forcing you to think differently about how you interact with this tool, and it puts some guard rails around it. So it starts working with you as a facilitator and a thinking partner.", 43),
    "bm_baseline": ("bm_teams", "if you can set a consistent baseline for the whole team and build some consistent tools, you can level everybody up", 276),
    "bm_epic": ("bm_v7", "So the user story was the unit of work for a single engineer in the past. I contend that now the epic is the unit of work for a developer.", 217),
    "bm_epicspec": ("bm_v7", "And that epic file is really a spec.", 358),
    "bm_lenses": ("bm_heavy", "It has internal these lenses. It will automatically check the code, do different checks on it, improve the code before it even tells you it's done, produce tests", 460),
    "bm_waterfall": ("bm_live5", "We are not doing waterfall. I know some people said this feels like waterfall. This is not waterfall. We are not planning every detail up front like we used to.", 4515),
})

VOICES["bmad"] = dict(who="Brian Madison", thesis="bm_judge", beliefs=[
    ("Automate the work, keep the responsibility", "bm_responsibility"),
    ("The epic is the new unit of work", "bm_epic"),
    ("Start fresh when the context stops helping", "bm_fresh"),
    ("A shared baseline levels up the team", "bm_baseline"),
])

MEET[0][1]["bmad"] = "bm_control"
MEET[1][1]["bmad"] = "bm_durable"
MEET[2][1]["bmad"] = "bm_recognize"

NODE_QUOTES.update({
    "b_mary": ["bm_partner"],
    "b_spec": ["bm_epicspec"],
    "b_tickets": ["bm_waterfall"],
    "b_s_review": ["bm_lenses"],
    "b_done": ["bm_judge"],
})

# Who speaks in each source, shown next to the quote (Spec Kit has two voices).
for _k, _who in {"sk_guide": "Den Delimarsky", "sk_ghblog": "Den Delimarsky", "sk_denblog": "Den Delimarsky",
                 "sk_osf1": "Manfred Riem", "sk_osf2": "Manfred Riem"}.items():
    SOURCES[_k]["who"] = _who
for _k in [k for k in SOURCES if k.startswith("bm_")]:
    SOURCES[_k]["who"] = "Brian Madison"
NODE_QUOTES.pop("b_s_review", None)  # its caption is garbled ("It has internal these lenses")
