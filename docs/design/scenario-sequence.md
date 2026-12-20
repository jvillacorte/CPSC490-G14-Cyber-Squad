# UML Sequence for Scenario and Report Flow

* **Epic:** Issue #22 (Develop an interactive and secure cybersecurity training environment), Issue #23 (AI-Driven Cybersecurity Incident-Response Training Simulator)
* **Design Task:** Issue #57 (UML sequence diagram for critical scenario flow)
* **User Stories / Objectives:** #24, #25, #26, #27, #28, #29, #30, #31, #32

## Overview
This diagram follows the planned scenario from configuration through
investigation and completion to an after-action report. It shows logical
responsibilities and data handoffs, not finalized method signatures. The
NRP.ai adapter, objective evaluator, complete response controller, and report
generator are not implemented in the current prototype.

![Sequence diagram showing scenario generation, validation, and loading.](./images/sequence.png)

*Figure 5a — Planned scenario generation and loading.*

![Sequence diagram showing repeated investigation actions, completion, and report generation from state, action history, and objective results.](./images/sequence-actions.png)

*Figure 5b — Planned investigation, completion, and reporting.*

Time moves from top to bottom. Splitting the sequence into two panels keeps
the participants and messages readable. The loop in Figure 5b represents
multiple investigation or response actions; reporting follows completion
rather than each checked action.

## Mermaid Source

```mermaid
sequenceDiagram
    actor Student
    participant UI as Desktop
    participant App as Application controller
    participant AI as AI integration
    participant Check as Validator and loader
    participant Engine as Engine and state

    Student->>UI: Select scenario parameters
    UI->>App: Start scenario
    App->>AI: Request scenario
    Note over AI: Generator and adapter request JSON from NRP.ai
    AI->>Check: Generated scenario data
    alt Data rejected
        Check-->>AI: Validation errors for correction
        Note over AI,UI: On failure show an error. Retry limits are not set
    else Data accepted
        Check->>Engine: Load validated scenario
        Engine-->>UI: Initial simulated state
    end
```

```mermaid
sequenceDiagram
    actor Student
    participant UI as Desktop
    participant IR as Response controller
    participant Engine as Engine and state
    participant Eval as Objective evaluator
    participant App as Application controller
    participant Feedback as Feedback generator

    loop Investigation and response
        Student->>UI: Inspect or request an action
        UI->>IR: Send action
        alt Action valid
            IR->>Engine: Apply action
            Note over Engine: Update state and record action
            Engine-->>UI: Updated simulated state
        else Action invalid
            IR-->>UI: Reject without changing state
        end
    end
    Engine->>Eval: State for objective checks
    alt All objectives met
        Eval->>App: Objectives met
    else Student chooses to finish
        Student->>UI: Finish scenario
        UI->>App: Complete scenario
    end
    App->>Feedback: Request after-action report
    Engine-->>Feedback: Scenario context and action history
    Eval-->>Feedback: Met and missed objectives
    Note over Feedback: Request text through the NRP.ai adapter
    Feedback-->>UI: Report text
    UI-->>Student: Present report
```

The **desktop** collects the student's selections and actions. The
**application controller** coordinates starting and completing an attempt;
the **AI integration** represents the scenario generator, adapter, and
feedback generator, with NRP.ai external to the application. The
**validator and loader** are shown together to keep the picture readable:
validation must succeed before loading. The **response controller** checks
actions, the **engine** owns in-memory state and action records, and the
**objective evaluator** checks progress for completion and reporting.

A local fixture is another planned input to the validator and loader, but is
omitted from this generated-scenario path. The current prototype can run a
local sample or load JSON, validate it, and perform basic simulated actions;
it does not yet implement the full sequence. Retry limits, timeouts, the
exact report-triggering interface, and the information sent to NRP.ai remain
open. The diagram does not settle those details.