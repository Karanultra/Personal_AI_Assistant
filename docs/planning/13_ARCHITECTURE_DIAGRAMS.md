# Windows architecture diagrams

These 20 diagrams describe the **proposed independent Windows implementation**. D01–D11 match the eleven named diagrams in the available 13-phase request. D12–D20 extend that set to cover the current review. The separate promised master prompt has not arrived, so correspondence to its unnamed twenty-item list remains blocked. The original research document's fifteen Mac/conceptual diagrams remain unchanged.

D03, D06 and D16 now show mandatory ongoing model input, concurrent correction and independent revocation. A native stream is a candidate until the provider and release gates pass. No diagram claims the provider has already qualified. D05 covers unfamiliar interfaces, D08 and D09 protect against duplicate effects, D11 separates private takeover and D20 connects the packaging and user gates. The [eight acceptance examples](02_FEATURE_ANALYSIS.md#dynamic-task-examples) share these paths.

Details and numerical limits are owned by [architecture](03_SYSTEM_ARCHITECTURE.md), [concurrency](CONCURRENCY.md), [contracts](06_AGENT_INTELLIGENCE.md), [memory](MEMORY_ARCHITECTURE.md) and [release](OPEN_SOURCE_RELEASE.md). Arrows indicate message or control flow. Input admission remains serialized even where observation and reasoning overlap. Every active state permits Stop, including transitions omitted from a simplified diagram.

## D01 High-level architecture

```mermaid
flowchart LR
 U[User] --> Q[Qt panel and tray]
 Q --> S[Session coordinator]
 W[Approved Windows source] --> O[Continuous observer]
 O --> F[Disclosure filter]
 F --> M[Provider adapter]
 S --> M
 M --> V[Proposal validator]
 V --> A[Local approval and input gate]
 A --> D[Single dispatcher]
 D --> W
 O --> R[Outcome verifier]
 D --> R
 R --> S
 U --> X[Independent Stop]
 X --> A
```

## D02 Low-level architecture

```mermaid
flowchart TB
 subgraph UI["Qt main thread"]
 P[Panel] --- T[Tray]
 P --- H[Overlay]
 end
 subgraph Py["Coordinator process"]
 S[Async session] --> C[Context and planner]
 C --> M[Provider manager]
 S --> G[Policy and grants]
 G --> D[Dispatcher]
 D --> V[Verifier]
 end
 subgraph N["Native helper processes"]
 W[WGC and D3D11 owner]
 A[UIA MTA owner]
 I[Input owner]
 X[Hotkey and takeover owner]
 end
 P --> S
 W --> R[Leased shared-memory slots]
 R --> S
 A --> S
 D --> I
 X --> I
 X --> S
 S --> P
```

## D03 Component interaction

```mermaid
sequenceDiagram
 participant U as User
 participant C as Capture owner
 participant L as Live observer
 participant S as Coordinator
 participant P as Planner
 participant D as Dispatcher
 par Continuous approved observation
  loop While session permission remains active
   C->>L: In-memory media through eligible streaming API
   L-->>S: Observable current-screen update
  end
 and Pending task work
  S->>P: Current goal and context
  P-->>S: Proposal with original revision
 and Concurrent user control
  U->>S: Correction or takeover
  S->>D: Revoke old authority immediately
  S->>L: Supported correction delivery
  S->>P: Cancel or revise obsolete work
 end
 S->>S: Reject stale revision and reconcile fresh evidence
 S->>D: Fresh target and single-use grant
 D-->>S: Receipt followed by independent verification
```

## D04 Data flow

```mermaid
flowchart LR
 PX[Pixels] --> JOIN[Timestamped observation]
 AX[Scoped UIA values] --> JOIN
 USER[User goal] --> CTX[Bounded context]
 JOIN --> MASK[Local masking]
 MASK --> CTX
 CTX --> MODEL[Authorized model]
 MODEL --> PROP[Strict proposal]
 PROP --> POLICY[Local validation]
 POLICY --> EFFECT[One attempted effect]
 EFFECT --> REC[Receipt]
 JOIN --> EV[Independent evidence]
 REC --> EV
 EV --> LEDGER[Task facts]
 LEDGER --> CTX
 LEDGER --> OPT[Opt-in redacted summary]
```

## D05 Agent execution loop

```mermaid
flowchart TD
 G[User outcome and constraints] --> SET[Resolve prior objects and goal dependencies]
 SET --> OBS[Discover permitted apps and controls]
 LIVE[Concurrent model observations and local events] --> OBS
 OBS --> PLAN[Rank permitted actions for one unmet predicate]
 PLAN --> TARGET{Unique current target and proof available?}
 TARGET -->|No| ASK[Clarify or report blocked]
 TARGET -->|Yes| GEN[Generate one typed proposal]
 GEN --> VAL{Valid and authorized?}
 VAL -->|No| ASK
 VAL -->|Yes| RUN[Revalidate and dispatch once]
 RUN --> VERIFY{Independent predicate satisfied?}
 VERIFY -->|Yes| LEFT{Goals remain?}
 LEFT -->|Yes| OBS
 LEFT -->|No| DONE[Recheck required outcomes and protected state]
 VERIFY -->|No or unknown| REC{Reconciled and safe to replan within budget?}
 REC -->|Yes| OBS
 REC -->|No| HOLD[Pause or report partial outcome]
 ASK -->|User resolves ambiguity| G
 STOP[Local Stop] --> REVOKE[Revoke and end session]
 CORR[User correction] --> PAUSED[Revoke old work and reconcile effects]
 PAUSED -->|Fresh user revision and authority| G
```

## D06 Real-time streaming pipeline

```mermaid
flowchart LR
 W[Approved Windows source] --> C[Independent WGC producer]
 C --> R[Three leased RAM or GPU slots]
 R --> F[Local disclosure and masking]
 F --> V[Bounded in-memory video transport]
 V --> G{Eligible native route and authorized source?}
 G -->|Native streaming candidate| L[Ongoing live observer]
 L --> U[Current-screen semantic updates]
 U --> S[Coordinator and planner]
 S --> H{Live health and local authority current?}
 H -->|Yes| A[Serialized guarded actions]
 H -->|No| B
 A --> W
 R --> T[Fresh local target evidence]
 T --> H
 G -->|Sampled or unknown| B[Live monitoring unavailable]
 V --> Q[No image files or disk spool]
 X[Stop] --> K[Revoke input and close media]
 K --> V
 K --> A
```

## D07 Voice processing pipeline

```mermaid
flowchart LR
 MIC[Consented microphone] --> PCM[Bounded PCM queue]
 PCM --> VAD[VAD and discontinuity checks]
 VAD --> STT[Local ASR or authorized Live]
 STT --> PART[Partial speech event]
 STT --> FINAL[Final utterance]
 PART --> REV[Revoke stale work on correction]
 FINAL --> INTENT[Update task intent]
 LIVE[Provider audio] --> OUT[Bounded playback queue]
 OUT --> SPEAK[Output device]
 VAD --> BARGE[User barge-in]
 BARGE --> REV
 BARGE --> CLEAR[Clear pending playback]
 MUTE[Mute] --> MIC
```

## D08 Action execution pipeline

```mermaid
flowchart TD
 P[Complete proposal] --> SCHEMA[Strict schema validation]
 SCHEMA --> ID[Resolve current real target]
 ID --> RISK[Classify actual consequence]
 RISK --> REVIEW{Specific review needed?}
 REVIEW -->|Yes| APPROVE{User approved exact effect?}
 REVIEW -->|No| GATE[Scope and epoch gate]
 APPROVE -->|No| DENY[Block or request new review]
 APPROVE -->|Yes| R{Nonrepeatable external effect?}
 R -->|No| GATE
 R -->|Yes| MARK{Unique durable reservation?}
 MARK -->|No| DENY
 MARK -->|Yes| GATE
 GATE --> RECHECK{Current live state and exact target?}
 RECHECK -->|No| DENY
 RECHECK -->|Yes| ONCE[Consume operation ticket once]
 ONCE --> BACK[UIA or browser or approved port or physical input]
 BACK --> RECEIPT[Delivery receipt]
 RECEIPT --> EVID[Fresh independent state]
 EVID --> VERDICT[Verified or unresolved outcome]
```

## D09 Error recovery

```mermaid
flowchart TD
 E[Failure or timeout] --> STAGE[Preserve raw error and stage]
 STAGE --> KNOWN{Effect known?}
 KNOWN -->|Unknown| RECON[Read actual state]
 RECON --> RES{Resolved?}
 RES -->|No| PAUSE[Hold equivalent effects across routes and ask user]
 RES -->|Yes| CLASS[Classify outcome]
 KNOWN -->|Known| CLASS
 CLASS --> OK{Goal satisfied?}
 OK -->|Yes| FACT[Record verified fact]
 OK -->|No| SAFE{Proven no effect and repeatable within limits?}
 SAFE -->|Yes| FRESH[Fresh target and new proposal]
 SAFE -->|No| BLOCK[Report failure or partial completion]
```

## D10 Security and permission

```mermaid
flowchart TD
 EV[Proposed action] --> MODE{Act mode permitted?}
 MODE -->|No| DENY[Block mutation]
 MODE -->|Yes| SCOPE{Target and destination allowed?}
 SCOPE -->|No| DENY
 SCOPE -->|Yes| EFFECT{Effect understood?}
 EFFECT -->|No| DENY
 EFFECT -->|Yes| CONSEQ{Consequential?}
 CONSEQ -->|Yes| USER{Specific user approval?}
 USER -->|No| DENY
 USER -->|Yes| FRESH[Validate binding and expiry]
 CONSEQ -->|No| FRESH
 FRESH --> STOP{Current revocation epoch?}
 STOP -->|Invalid| DENY
 STOP -->|Valid| ADMIT[Admit once]
```

## D11 Application state machine

```mermaid
stateDiagram-v2
 [*] --> Idle
 Idle --> Selecting: Start
 Selecting --> Observing: Scope granted
 Selecting --> Idle: Cancel
 Observing --> Planning: Goal available
 Planning --> Reviewing: Confirmation required
 Planning --> Executing: Permitted action
 Reviewing --> Executing: Specific grant
 Reviewing --> Paused: Declined or expired
 Executing --> Verifying: Receipt
 Verifying --> Planning: More work
 Verifying --> Completed: All outcomes verified
 Verifying --> Paused: Unknown effect
 Planning --> Paused: Correction or takeover
 Executing --> Paused: Revocation
 Reviewing --> PrivatePause: Authentication or payment
 PrivatePause --> Selecting: User resumes and reselects
 PrivatePause --> Stopped: Stop
 Paused --> Observing: Explicit Resume and fresh grants
 Observing --> Stopped: Stop
 Planning --> Stopped: Stop
 Reviewing --> Stopped: Stop
 Executing --> Stopped: Stop
 Verifying --> Stopped: Stop
 Paused --> Stopped: Stop
 Stopped --> [*]
 Completed --> Observing: Related task with fresh authority
 Completed --> Stopped: End session
```

## D12 Provider selection and switching

```mermaid
flowchart TD
 NEED[Required modalities and tools] --> CAPS[Intersect documented and account capabilities]
 CAPS --> PRIV{Recipient allowed?}
 PRIV -->|No| BLOCK[Blocked]
 PRIV -->|Yes| BUDGET{Reserve available?}
 BUDGET -->|No| BLOCK
 BUDGET -->|Yes| QUALIFY{Requested mode supported?}
 QUALIFY -->|Yes| OPEN[Open pinned adapter]
 QUALIFY -->|No| BLOCK
 OPEN --> STREAM[Normalize provider events]
 STREAM --> VALID[Complete schema proposal]
 CHANGE[Provider change] --> REVOKE[Revoke and close previous stream]
 REVOKE --> MIN[Rebuild minimal permitted context]
 MIN --> CAPS
 ERROR[Provider failure] --> PAUSE[Pause or bounded read-only retry]
```

## D13 Disclosure boundary

```mermaid
flowchart LR
 WIN[Selected window pixels] --> LOCAL[Local observation]
 UIA[Scoped control text] --> LOCAL
 LOCAL --> SENS[Sensitivity and scope checks]
 SENS -->|Cannot isolate| HOLD[Keep local or pause]
 SENS -->|Allowed| MASK[Mask and crop]
 MASK --> PREVIEW[Disclosure preview]
 PREVIEW --> PROFILE[Approved endpoint and model]
 PROFILE --> UP[Authorized upload]
 OTHER[Unrelated private window] --> EXCLUDE[Excluded from source]
 STOP[Consent revoked] --> CLOSE[Close stream and discard pending export]
```

## D14 Local IPC ownership

```mermaid
sequenceDiagram
 participant Q as Coordinator
 participant C as Capture helper
 participant R as Shared slots
 participant A as Input helper
 Q->>C: Versioned session handshake
 C-->>Q: Peer and source identity
 C->>R: Publish complete generation
 C-->>Q: Slot reference and capture time
 Q->>R: Claim and copy valid lease
 Q->>R: Release lease
 Q->>A: Single-use ticket and epoch
 A->>A: Final local epoch check
 A-->>Q: Receipt or rejection
 Q->>C: Stop
 C->>R: Invalidate and release
 C-->>Q: Closed acknowledgement
```

## D15 Memory and compression

```mermaid
flowchart TD
 EVENT[Verified event] --> TASK[RAM task ledger]
 GOAL[Current goal and correction] --> CONTEXT[Bounded working context]
 TASK --> CONTEXT
 CONTEXT --> LIMIT{At 75 percent budget?}
 LIMIT -->|Yes| COMP[Summarize facts with provenance]
 COMP --> CONTEXT
 LIMIT -->|No| MODEL[Filtered provider view]
 TASK --> OPT{Persistence opted in?}
 OPT -->|No| DROP[Clear on session end]
 OPT -->|Yes| REDACT[Redacted summary]
 REDACT --> STORE[Protected SQLite values]
 STORE --> EXPIRE[Seven days or 100 entries]
 RESET[User reset] --> DROP
 RESET --> EXPIRE
```

## D16 Interruption race

```mermaid
sequenceDiagram
 participant U as User
 participant H as Local control owner
 participant S as Coordinator
 participant L as Live observer
 participant P as Planner
 participant A as Input owner
 S->>P: Task at revision N
 Note over L: Media input continues during reasoning and actions
 U->>H: Correction or takeover
 H->>A: Revoke current epoch immediately
 H->>S: New instruction revision
 S->>L: Deliver correction through supported API
 S->>P: Cancel old task proposal
 P-->>S: Late proposal at revision N
 S->>S: Reject obsolete proposal
 L-->>S: Current scene and revised-task response
 S->>S: Reconcile with fresh post-correction local evidence
 Note over S,A: Explicit Resume required after manual takeover
 S->>A: New grant only after current target check
 U->>H: Stop
 H->>A: Terminal revocation
 H->>S: Close session and media
 S->>L: Close stream and release temporary buffers
```

## D17 Queue pressure

```mermaid
flowchart TD
 P[Producer event] --> KIND{Event class}
 KIND -->|Stop| LATCH[Independent latched epoch]
 KIND -->|Frame| LEASE{Free slot?}
 LEASE -->|No| DROP[Count dropped sample]
 LEASE -->|Yes| NEW[Publish newest generation]
 KIND -->|UIA| COAL[Coalesce keyed invalidations]
 COAL --> DIRTY[Overflow marks tree dirty]
 KIND -->|Audio| AQ{Bounded queue available?}
 AQ -->|No| DISC[Mark discontinuity and pause speech]
 AQ -->|Yes| ASR[Process chunk]
 KIND -->|Receipt| RESERVED[Reserved result queue]
 RESERVED --> LOST[Overflow blocks next mutation]
```

## D18 Cross-application workflow

```mermaid
sequenceDiagram
 participant U as User
 participant S as Coordinator
 participant C as Calculator
 participant N as Notepad
 U->>S: Calculate expression and transfer result
 S->>U: Request Calculator scope and explain intended transfer
 U-->>S: Grant selected source and transfer scope
 S->>S: Check live readiness for Calculator
 S->>C: Authorized UI steps
 C-->>S: Fresh result evidence
 S->>S: Independent arithmetic comparison
 S->>U: Request Notepad source and insertion point
 U-->>S: Confirm destination or decline
 alt New grant and current visual evidence
 S->>S: Rebind source and renew stream context
 S->>N: Enter verified value
 N-->>S: Actual editor readback
 S->>S: Compare source and destination
 S-->>U: Report both verified outcomes if matched
 else Denied or unreconciled
 S-->>U: Report calculation only and unresolved transfer
 end
```

## D19 Cost admission

```mermaid
flowchart TD
 CALL[Proposed provider call] --> PRICE{Known price and units?}
 PRICE -->|No| BLOCK[Pause paid submission]
 PRICE -->|Yes| MAX[Estimate bounded input and max output]
 MAX --> LEFT{Budget can reserve?}
 LEFT -->|No| BLOCK
 LEFT -->|Yes| HOLD[Reserve by unique call ID]
 HOLD --> RUN[Submit authorized evidence]
 RUN --> USAGE{Final usage received?}
 USAGE -->|Yes| SETTLE[Reconcile actual charge once]
 USAGE -->|No| KEEP[Keep reservation and mark uncertain]
 SETTLE --> LIMIT[Show balance and thresholds]
 KEEP --> LIMIT
 STOP[Stop or cap] --> CLOSE[Close paid media interval]
```

## D20 Build and release

```mermaid
flowchart LR
 PR[Contributor change] --> STATIC[Lint and contract checks]
 STATIC --> BUILD[Locked Windows x64 build]
 BUILD --> SCAN[Dependency and license review]
 SCAN --> ART[Unsigned review artifact]
 ART --> USER{User evidence for live and workflow gates?}
 USER -->|Fail or unknown| HOLD[Withhold release]
 USER -->|Pass| APPROVE[Maintainer release approval]
 APPROVE --> SIGN[Protected signing job]
 SIGN --> SETUP{X8 and affected gates pass on packaged build?}
 SETUP -->|No| HOLD
 SETUP -->|Yes| PUBLISH[Authorized GitHub release and support matrix]
 PUBLISH --> UPDATE[Manual update and publisher verification]
 UPDATE --> IDLE[Install while agent idle]
 IDLE --> FRESH[Fresh consent and compatibility check]
```
