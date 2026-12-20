# Windows agent design

## Mandatory live architecture

The coordinator runs two concurrent flows. One continuously captures, filters and streams the approved scene to an eligible live observer. The other plans, validates, dispatches and verifies one desktop effect at a time. The first flow has no dependency on completion of a planning response or an action.

The live observer reports relevant screen changes into the coordinator while work is pending. The planner may be the same provider or a separate model. A separate planner must receive revised semantic facts and cancellation from the live observer. Merely attaching video to a conversational frontend does not establish that feedback path. Whole-system eligibility requires all six capabilities in [the streaming contract](04_SCREEN_STREAMING.md#required-behavior-and-separate-capabilities).

No route is currently fully qualified. Proposed new responsibilities extend ProviderManager and EventManager with a LiveSession owner and a LiveCapabilityGate. They manage bounded media, stream health, model-observed changes and correction delivery. Their output is evidence or a blocked state, never direct desktop input.

## Ownership

This refines the [baseline runtime design](../../WINDOWS_AGENT_IMPLEMENTATION_PLAN.md#3-runtime-architecture-and-contracts). Proposed methods describe contracts. The [source report](../../SKYDIVE_ARCHITECTURE_ANALYSIS.md#2-system-architecture) is a separate reconstruction. No private OpenAI architecture is assumed.

|Owner and interface|Receives → produces|Direct dependencies and communication|Invariant|
|---|---|---|---|
|Agent orchestrator · SessionController.accept, finish|UserIntent, Stop, Verdict → state transition, status, next work|Sole writer on coordinator loop. Calls planner and scheduler. Publishes immutable UI notices.|One foreground task. Every change to intent increases revision.|
|Task planner · TaskPlanner.revise, reconcile|Goal, facts, constraints → ordered unmet predicates with app scope|ContextManager and bounded provider proposal. Stores a small acyclic dependency list.|A revised goal may keep verified facts but cannot retain stale authority.|
|Event manager · EventManager.publish, drain|Sequenced producer event → ordered delivery or explicit overload|Bounded queues and coalescing, independent local stop latch.|Never drop a grant revocation or deliver an obsolete revision.|
|Context manager · ContextManager.compact|Authoritative goal, window state, recent evidence → bounded provider view|Reads ledger and preference store. Filters through Disclosure before provider submission.|Screen content remains untrusted data even after summarization.|
|Action generator · ActionGenerator.next|Next predicate, legal actions, observation → one candidate|ProviderManager or deterministic local match. No native handle.|Propose, never authorize. Ambiguity produces a question.|
|Action validator · Policy.assess, GrantStore.consume|Candidate, live focus, grant, limits → deny, review or single-use ticket|Schema parser, local policy, fresh target and trusted confirmation UI.|Unknown action or risk fails closed.|
|Action executor · Dispatcher.commit|Valid ticket and target → Receipt|Only caller of native input, scoped browser or approved app adapter. Final epoch check at owner.|One mutation in flight. Record attempted delivery separately.|
|Result verifier · Verifier.check|Receipt, expected predicate and later independent observation → Verdict and evidence reference|UIA readback, DOM, local approved file read or scoped visual comparison.|Reject pre-action evidence. No automatic success on delivery.|
|Recovery manager · RecoveryManager.classify, replan|Mismatch, timeout or lost target → wait, alternate, ask or terminate|Scheduler and ledger, no direct action path.|No second attempt on an uncertain external effect.|
|Interruption manager · InterruptManager.pause, correct|Physical takeover, new instruction, voice activity or emergency → revoked epoch and cancellation|Local native gate first, then all queues and provider cancellation.|Resume requires fresh state. Stop is terminal for this session.|
|Memory manager · MemoryManager.retain, expire, reset|Approved preferences and redacted evidence → scoped record or tombstone|Single SQLite writer and current-user protection. No live action handles.|Never persist an approval, key in cleartext or replayable input.|
|Model provider manager · ProviderManager.switch, propose, open_stream|Six-capability profile, permitted media and budget → stream events, proposals or blocked state|Independent media sender, event receiver and correction control with provider-specific semantics.|One action-planning owner. Continuous observation does not wait for its response. Failed routing never widens consent.|

## Live observation records

Add stream ID/epoch, frame capture time, submission time, optional real provider acknowledgement, current scene revision and correction revision to existing local records. Keep the model's known visual context and the local latest observation separate. If the provider does not expose a frame-consumed identifier, mark that field unknown. Never stamp the latest local frame onto a provider proposal as though the model had seen it.

A correction revokes old authority immediately, preserves valid completed facts and starts a new instruction revision. Media continues under the same permission while a supported correction is delivered. Resume requires fresh screen information after the correction, a reconciled current goal and a new proposal. Material screen changes invalidate affected proposals even when the user's goal did not change.

A model-aware update must contain observable current information used in task progress. Transport receipts establish delivery milestones only. Fresh local UIA evidence helps prevent wrong-target input but cannot substitute for C3 model understanding. The final dispatcher checks both instruction/scene validity and current local target geometry.

## Message lifecycle

Every asynchronous message carries schema version, session ID, task ID, instruction revision, scope epoch, producer sequence, local monotonic timestamp and correlation ID. Visual messages add frame sequence, source timestamp and geometry revision. Each command and receipt also carry an operation ID. Validate type, size and sender before decoding content. Separate scope revision from frame sequence. A new frame from the same still-valid target need not invalidate an operation. A changed window does.

1. The UI acquires explicit permission, starts a task and emits a goal. The coordinator attaches a revision, mode and budget. Guide cannot request any mutating capability.
2. The observer joins the latest authorized frame with current UIA information, flags untrusted text and publishes an immutable Observation. Missing or stale values remain unknown.
3. The planner records desired state. Only filtered evidence goes to the chosen provider. Incomplete stream chunks update the UI or parser only. The generator emits an [action](06_AGENT_INTELLIGENCE.md#schema).
4. The validator re-resolves target identity, computes risk locally and obtains any required review. Dispatch consumes a ticket exactly once. The verifier reads independent new evidence and reports a result or an evidence gap.
5. The orchestrator updates context, replans or closes. User changes and stop events can interrupt every stage. See [execution ownership](CONCURRENCY.md), [memory](MEMORY_ARCHITECTURE.md) and [diagrams](13_ARCHITECTURE_DIAGRAMS.md).

## Architecture choice

|Approach|What to adopt|Limit|
|---|---|---|
|[ReAct](https://arxiv.org/abs/2210.03629) style|Interleave decisions with feedback|A reasoning trace is unnecessary and does not establish safety.|
|Planner and executor|Separate intent and effect authority|Long precomputed sequences go stale.|
|State machine|Explicit lifecycle and legal transitions|Avoid enumerating every application state.|
|Event-driven|React immediately to focus, speech and revocation|Bound bursts and prioritize local control.|
|Hierarchical goals|Keep cross-app outcomes and dependencies|Keep plans shallow to prevent loops.|
|Single agent|One decision owner and one input authority|Delegate read-only work when needed.|
|Multiple agents|Independent observation or document review later|Concurrent actuators can race for focus.|
|Asynchronous processing|Overlap capture and inference|Enforce causal evidence after each mutation.|

Choose an event-driven, single-owner planner and executor with a finite lifecycle and short, revisable goals. Use asynchronous work for observation and inference. A workflow finishes on satisfied predicates, never on a count of model turns.

## General computer use and evidence

Keep the twelve owners above. Extend their messages to support unfamiliar apps and [groups A–G](02_FEATURE_ANALYSIS.md#general-computer-use-requirements). Application names constrain the goal and the allowed surface. They never select a prerecorded click sequence.

|Owned record|Producer and consumer|Required information and invalidation|
|---|---|---|
|GoalGraph|TaskPlanner → SessionController|Latest user revision, desired states and quantities, prerequisites, exclusions, risk and independent proof requirements. A change invalidates only affected facts but revokes all outstanding tickets.|
|AffordanceIndex|Grounder → ActionGenerator|Scoped app inventory, window generation, control role, enabled actions, bounded visual region, ambiguity and current state from UIA, managed DOM or live vision. Hidden and conflicting candidates remain ineligible.|
|ReferenceSet|EvidenceLedger → ContextManager|Locally attributed object IDs from a verified operation, including tab creation groups. Rebind against the live session. No inherited grant.|
|Effect descriptor|Policy → ReviewDialog and Dispatcher|Real-world effect, exact object, current and desired value, account, recipient, destination, content version, maximum cost and expiry as applicable. Same effect policy across all physical and direct routes.|
|Pending effect|GrantStore and protected storage → Dispatcher|One reservation per consequential intent before the final ticket. Missing durability or unresolved previous attempt blocks admission. See [persistence](MEMORY_ARCHITECTURE.md#references-and-unresolved-effects).|
|Outcome evidence|Verifier → RecoveryManager and planner|Independent post-admission observation, object identity, expected and actual change, unchanged protections, provenance and certainty. Acknowledgement cannot close a goal.|

The coordinator derives a finite set of eligible next operations from currently available controls and declared tool capabilities. Prefer a narrow semantic interaction. A visual alternative requires a current grounded region, a safe effect classification and a reliable way to verify the outcome. Read to reduce uncertainty, ask when intent is ambiguous and withhold unsupported effects. An optional tool can improve an individual action or supply independent evidence. It cannot own a goal, inject input directly or authorize itself.

When the user moves to another application, bind a new grant and source, keep only the minimum verified handoff value and wait for the live observer to understand the new scene. A private handoff pauses the task. A remaining unsupported step yields a partial report even when earlier predicates passed. [X6 and X7](14_TESTING_STRATEGY.md#additional-feasibility-experiments) challenge these boundaries.
