# Design — Scenario loader

> Epic: #23 · Story: #37 · Feature: #203 · Tasks: #204, #205, #206, #207, #208
> Owner: danjobo · Sprint: 4 · Status: draft
> Specification: [`../specs/ai-scenarios.md`](../specs/ai-scenarios.md), "Scenario loader" section (FR-24, FR-26 to FR-32, FR-24.1 to FR-32.4, AC1 to AC7)

## Summary

The scenario loader turns a validated scenario into the simulated desktop
that the student investigates. Part of it already exists: the prototype loads
a scenario's files, processes, connections and scripted malware event, and
rejects invalid scenarios without disturbing the one being played. Scenario
log entries and incident-response objectives are designed here and
implemented in CPSC 491. This document fixes where the loader sits in the
architecture, the components it works with and their interfaces, what the
prototype implements today, the order of events during one load, the states
the application passes through while loading, and the decisions behind each
choice. Requirement IDs such as FR-31.4 point to the specification, and tags
such as [AC6] point to the acceptance criteria of #37.

## 1. Context

A training scenario arrives as data: one JSON document that describes an
incident on a fictional computer. Data on its own cannot be investigated. The
student needs a file explorer with files in it, a process manager with
programs running, a log that already holds the history of the incident, a
network viewer with connections, and a list of objectives to work towards.
Loading is the step that turns the description into those working tools, and
it is the point at which any mistake in the data would become a mistake the
student sees.

Scenarios come from three places. NRP.ai generation (#35) produces new ones;
local fixtures are hand-written scenarios that the tests use and that the
student can play when NRP.ai is unavailable; and the built-in sample is the
scenario the prototype starts with. The student can also choose a scenario
file saved earlier. The architecture (Figure 1, [`architecture.md`](architecture.md))
requires all of them to pass the Pydantic validator (#36) before the loader
uses them, and requires the loader to load all of a scenario or none of it, so
the simulation is never left half-built (NFR-2, NFR-3).

Loading also has to respect what is already running. A student may load a
new scenario while in the middle of another one, or start the same scenario
again to have another attempt. In both cases the new scenario either replaces
the old one completely or, if it is rejected, leaves the old one exactly as it
was. Each attempt gets its own empty action history, which the after-action
report (#39) depends on (FR-31.4, FR-31.6, FR-32.4, NFR-6) [AC6] [AC7].

## 2. Components and interfaces (#204)

![Figure 15: Scenario loader components: four scenario sources send scenario data to the application controller, which asks the scenario loader to load it; the loader has the Pydantic validator check it and, if it is valid, creates a new simulation engine that builds the initial simulation state and an empty action history; the controller swaps the new engine in, and the desktop views read it through change notifications.](images/loader-components.png)

*Figure 15 — Scenario loader components. Solid arrows are calls or data
handed over; the dotted arrow is a change notification. The green dashed box
is the in-memory simulation core; orange boxes are sources that come from
outside the application's own files.*

Figure 15 shows loading as a funnel. At the top are the four places a
scenario can come from, and every one of them hands its data to the same
component, the application controller. The figure is meant to make one point
clear: there is a single way into the simulation, so a generated scenario, a
fixture, the sample and a file the student chose are all treated identically,
and none of them can skip validation.

Following the arrows downward shows how a scenario gets in. The controller
passes the data to the scenario loader, which first asks the Pydantic
validator to check it, both against the schema and for the cross-references
between its parts. If the validator returns errors, the loader reports a
rejection to the controller and nothing else happens. If it returns a
validated scenario, the loader creates a new simulation engine from it. The
engine builds the complete initial state, from files and running processes to
log entries, connections, the held malware event and objectives marked not
met, and starts an empty action history. Only then does the loader hand the
new engine to the controller, which makes it the active scenario. From that
moment the desktop views read the new engine and are notified whenever it
changes (FR-31.1, FR-31.5, FR-32.1) [AC1] to [AC5].

| Component | Responsibility | Interface |
|---|---|---|
| Application controller | Keeps the active scenario and its engine; asks the loader for a new one and swaps it in only when it is complete | `start_scenario(data) -> Scenario`; `restart_scenario()`; property `engine` |
| Scenario loader | Reads a scenario file when one is chosen, validates the data, and builds a complete new engine from it | `load_scenario_file(path) -> Scenario`; `build_simulation(scenario) -> SimulationEngine` |
| Pydantic validator | The `Scenario` model and its validators: field types and values, then the cross-reference checks | `Scenario.model_validate(data)`, `Scenario.model_validate_json(text)`; raises `ValidationError` |
| Simulation engine | Builds the initial simulation state in its constructor, is the only writer of that state afterwards, and notifies subscribers of every change | `SimulationEngine(scenario, clock)`; read properties `paths`, `processes`, `connections`, `events`, `objectives`; `subscribe(callback)` |
| Desktop views | Show the active engine's state and forward the student's actions | Subscribe to the engine; read its properties after each notification |

`load_scenario_file`, `start_scenario`, the `Scenario` model, the engine's
constructor and `subscribe` exist in the prototype today; `build_simulation`,
`restart_scenario` and the `objectives` property are added in CPSC 491, when
loading moves out of the controller into the loader.

**The engine is built, not changed.** The loader never empties the active
engine and refills it. It always creates a new engine, and the old one is
simply no longer used. This is what makes loading all or nothing: until the
controller swaps the new engine in, the old one is untouched, and if anything
fails before that point there is nothing to undo (FR-31.5 to FR-31.7).

**Log entries and objectives.** When the scenario format gains log entries
and objectives (#34), the engine's constructor converts each log entry's
offset into a time before the load time and adds the entries in time order,
followed by the generated "Scenario started." entry. It creates the objectives
in their order, each marked not met, and exposes them through an `objectives`
property for the objective evaluator (#31, #32) and the objective list. The
loader itself does not interpret objectives; it only makes sure they exist
when the scenario starts (FR-28.1, FR-28.2, FR-30.1) [AC3] [AC5].

## 3. Current implementation (#204)

The prototype already implements the core of this design, in four files
under `prototype/`. **`scenario/models.py`** defines the `Scenario` model
with a title, a description, at least one file, and optional processes,
connections and a scripted malware event. The model rejects unknown fields
and does not convert values from one type to another, and its validators
check that file paths are absolute and normalized, that addresses are valid
IP addresses and ports are in range, and the six cross-references listed in
the specification: unique paths, no path that is both a file and a folder,
unique process IDs and connection IDs, initial connections that name an
existing process, and a malware connection that belongs to its own process.

**`scenario/loader.py`** reads a scenario file as UTF-8 text and validates
it in one step. **`sim/controller.py`** validates the data it is given,
creates a new `SimulationEngine`, and only after both succeed stores the new
scenario and engine as the active ones; a `ValidationError` raised on the way
therefore leaves the previous scenario in place. **`sim/engine.py`** builds
the initial state in its constructor: the files and the folders above them,
each file's timestamps, every process in the RUNNING state, every connection,
the held malware event, an empty action list, and a log containing a single
"Scenario started." entry. In **`ui/window.py`**, the start screen offers the
sample and a file dialog, shows read errors and validation errors in message
boxes, and on success subscribes the desktop views to the new engine and
refreshes them.

Measured against the acceptance criteria of #37, this already meets AC1,
AC6 and AC7, and it loads processes and connections, so AC2 and AC4 are met in
behavior and need only tests of their own. The existing tests that cover
loading are `test_load_generated_json_into_simulation`,
`test_load_json_file_and_navigate_from_root`,
`test_invalid_scenarios_are_rejected`, `test_reject_invalid_simulated_activity`,
`test_reject_invalid_json_without_replacing_active_simulation`,
`test_invalid_file_and_cancel_keep_active_scenario`,
`test_unreadable_file_is_reported`, `test_start_inspect_delete_and_restart`,
`test_managers_show_scripted_activity_and_containment` and
`test_restart_restores_files_and_separate_action_history`. What is missing is
the data for AC3 and AC5: the scenario format has no log entries and no
objectives yet, so the log starts with only the generated entry and there is
nothing to mark not met. The design in this document adds them without
changing the parts that work (#129, #130).

## 4. Loading one scenario, step by step (#205)

![Figure 16: Scenario loading sequence: the student chooses a scenario; a file is read first, and an unreadable file ends with a read error; the controller asks the loader to load the data, the loader asks the validator to check it; invalid data ends with a validation message and the active scenario unchanged; valid data becomes a complete new engine, the controller replaces the active engine in one step, and the desktop views subscribe to it and show the new scenario.](images/loader-sequence.png)

*Figure 16 — Scenario loading sequence. Each participant is a column; time
runs downward. Numbered arrows are messages; boxes labelled opt, break and
alt show an optional part, an early exit, and alternative outcomes.*

A sequence diagram arranges the components of Figure 15 along time. Each
component is a vertical line, each arrow is one message numbered in the order
it happens, and dashed arrows are replies. An *opt* box happens only in some
cases, a *break* box ends the sequence early, and an *alt* box shows
alternatives of which exactly one happens. The diagram is mostly about the
alternatives, because the difficult part of loading is not the success but
making sure that every failure leaves the student where they were.

The sequence starts when the student chooses the sample, a fixture or a file
(1). Only a file needs reading first, so that step is in an *opt* box: the
start screen reads it as UTF-8 text (2), and if it cannot, a *break* box ends
the sequence with a read error while the active scenario stays as it was (3).
Otherwise the screen passes the data to the controller (4), the controller
asks the loader to load it (5), and the loader asks the validator to check it
(6).

The first branch of the *alt* box is rejection. The validator returns the
errors (7), the loader reports the rejection (8), and the errors travel back
to the screen (9), which shows a validation message (10). Nothing was built,
so there is nothing to undo, and the active scenario is unchanged. The second
branch is success. The validator returns the validated scenario (11), and the
loader creates a new engine from it (12). The note shows everything the engine
builds before it returns: files and folders, running processes, the
scenario's log entries followed by "Scenario started.", the connections, the
held malware event, objectives marked not met, and an empty history. The
complete engine goes back to the loader (13) and on to the controller (14),
which replaces the active engine in a single step (15). Only then does the
screen show the new title and description (16), subscribe to the new engine
(17), read its state (18), and show the student the new scenario (19)
(FR-31.1 to FR-31.6, FR-32.2) [AC6] [AC7].

This sequence picks up where the NRP.ai generation sequence (Figure 13) ends,
and it expands the single loading step of the overall scenario sequence
(Figure 5, [`scenario-sequence.md`](scenario-sequence.md)).

## 5. The application's scenario state while loading (#206)

![Figure 17: Scenario loading lifecycle: from No scenario, choosing or generating a scenario leads to Validating; an accepted scenario leads to Building new state and then Active scenario; a rejection or a failed build leads to a decision that returns to No scenario if none was active, or keeps the previous active scenario unchanged; from Active scenario, choosing another scenario leads to Validating and restarting leads to Building new state.](images/loader-states.png)

*Figure 17 — Scenario loading lifecycle. Each rounded box is a state of the
application; the diamond is a decision; each arrow is labelled with its
trigger or condition.*

A state diagram describes one thing by the situations it can be in and the
events that move it between them. Here the thing is the application itself,
seen only from the point of view of loading: either no scenario is loaded, a
scenario is being validated, a new state is being built, or a scenario is
active. Where Figure 16 follows one load, Figure 17 shows every load at once,
which makes it the clearest place to check that no path leaves the
application half-loaded.

The application starts with *No scenario*. Choosing or generating a scenario
moves it to *Validating*. If the validator accepts the scenario, it moves on
to *Building new state*, and when the new state is complete and swapped in,
to *Active scenario*. While a scenario is active, every action the student
takes keeps it in the same state, and two events start a new load. Choosing
another scenario goes back to *Validating*, because the new data has to be
checked. Restarting goes straight to *Building new state*, because the
scenario's initial data was already validated when it was first loaded.

The diamond is the part of the diagram that carries the main design rule. A
rejected scenario and a failed build both lead to it, and it sends the
application back to whichever state it was in before the load began: *No
scenario* if nothing was active, or *Active scenario* with the previous
scenario unchanged. There is no arrow from *Validating* or *Building new state*
into a state where part of the new scenario is visible, and that absence is
the all-or-nothing requirement drawn as a picture (FR-31.4, FR-31.7, FR-32.4,
NFR-3) [AC6] [AC7].

## 6. Key decisions (#207)

| Decision | Options considered | Choice | Why |
|---|---|---|---|
| How a new scenario replaces the active one | Empty the active engine and refill it; build a complete new engine and swap it in | Build a new engine, then swap | Nothing changes until the new state is complete, so a failure needs no undo and the old scenario stays intact (NFR-3); this is what the prototype already does |
| Where cross-reference checks live | In the loader, after validation; in the Pydantic model, as validators | In the Pydantic model | Validation is then one step with one list of errors, and a scenario that passes validation is guaranteed to be loadable; the prototype already checks six cross-references this way |
| Where system log entries come from | Only from the scenario; only from the sandbox during play; both | Both | The scenario provides the history before the student arrives, which AC3 requires and which is part of the investigation; the sandbox adds what happens during play, as it does today |
| How log entry times are written | Absolute dates and times; offsets before the scenario starts | Offsets before the start | A scenario then reads naturally whenever it is played, and a model generating it does not have to invent plausible dates |
| Who starts and who checks objectives | The loader creates them and also decides when they are met; the loader creates them, and the objective evaluator (#31, #32) checks them | Loader creates, evaluator checks | Keeps the loader limited to setting up the starting state; completion depends on the student's actions, which the evaluator already observes |
| How many ways into the simulation | Separate paths for generated scenarios, fixtures and the sample; one path for all | One path | Every scenario is validated the same way, and a fixture that loads in a test proves a generated scenario of the same shape will load too |

The decision that most shapes the design is the first one. Building a new
engine and swapping it in turns the hardest requirement, never leaving the
simulation half-loaded, into something that follows from the structure
instead of something every step must remember to do. The cost is that the
old and new state briefly exist side by side in memory, which is negligible
for scenarios of the size this project uses.

## 7. Not designed yet (#208)

The loader's core is implemented in the CPSC 490 prototype; the rest is
implemented in CPSC 491. The following parts are deliberately left open:

- **Log entries and objectives in the prototype.** Both are designed above,
  but they need the scenario schema to include them (#34) before the engine
  can load them, and objectives need the evaluator (#31, #32) to be useful.
- **Final field names.** The specification uses the data model's entities,
  SYSTEM_LOG_ENTRY and IR_OBJECTIVE; the exact field names in the scenario JSON
  are decided with the schema (#34), because the generator, the validator and
  the fixtures must all use the same names.
- **Where objectives are shown.** The objective list belongs to the scenario
  controls (#32), which decide its place on the screen.
- **Loading progress.** Scenarios in this project load almost instantly, so
  no progress indicator is designed; a much larger scenario would need one.
- **Versioning of the scenario format.** Saved scenario files will stop
  loading if the format changes. A version field would let the loader explain
  why, but it is not needed until the format is final.
- **Releasing the old engine.** When a new engine is swapped in, the desktop
  views stop reading the old one, but the old engine still holds their
  subscription until it is discarded. Removing the subscription explicitly is
  an implementation detail left for CPSC 491.

## Mermaid source

### Figure 15 — Components

```mermaid
flowchart TB
    subgraph SRC["Scenario sources"]
        direction LR
        Gen["NRP.ai generation<br/>#35"]
        Fixtures[("Local scenario<br/>fixtures")]
        Sample[("Built-in<br/>sample")]
        File["Scenario JSON file<br/>chosen by the student"]
    end

    subgraph CORE["Simulation core — in memory only"]
        Controller["Application controller<br/>keeps the active scenario"]
        Loader["Scenario loader<br/>#37 · builds a complete new state"]
        Validator{"Pydantic validator<br/>#36 · schema and<br/>cross-references"}
        Engine["New simulation engine<br/>only writer of state"]
        State[("Initial simulation state<br/>files · processes · log entries<br/>connections · held malware event<br/>objectives, not met")]
        History[("Action history<br/>empty for each attempt")]
    end

    subgraph UI["Presentation layer — PySide6"]
        Views["Desktop views<br/>file explorer · process manager<br/>log viewer · network viewer · objectives"]
    end

    Gen -->|scenario data| Controller
    Fixtures -->|scenario data| Controller
    Sample -->|scenario data| Controller
    File -->|scenario data| Controller
    Controller -->|load data| Loader
    Loader -->|validate| Validator
    Validator -->|Scenario or errors| Loader
    Loader -->|create from Scenario| Engine
    Engine -->|builds| State
    Engine -->|starts| History
    Loader -->|new engine or rejection| Controller
    Controller -->|title · description · errors| Views
    Engine -.->|change notifications| Views

    classDef store fill:#eef4ff,stroke:#3557b7,color:#111111
    classDef source fill:#fff4e5,stroke:#b54708,color:#111111
    class State,History,Fixtures,Sample store
    class Gen,File source
    style CORE stroke:#1a7f37,stroke-width:2px,stroke-dasharray:8 4
```

### Figure 16 — Loading sequence

```mermaid
sequenceDiagram
    autonumber
    actor Student
    participant UI as Start screen and<br/>desktop views
    participant Ctrl as Application<br/>controller
    participant Loader as Scenario<br/>loader
    participant Val as Pydantic<br/>validator
    participant Eng as New simulation<br/>engine

    Student->>UI: choose the sample,<br/>a fixture or a file
    opt scenario chosen from a file
        UI->>UI: read the file<br/>as UTF-8 text
        break file cannot be read
            UI-->>Student: read error,<br/>active scenario unchanged
        end
    end
    UI->>Ctrl: start_scenario(data)
    Ctrl->>Loader: load(data)
    Loader->>Val: validate(data)
    alt invalid or broken cross-reference
        Val-->>Loader: validation errors
        Loader-->>Ctrl: rejected(errors)
        Ctrl-->>UI: errors
        UI-->>Student: validation message,<br/>active scenario unchanged
    else valid
        Val-->>Loader: validated Scenario
        Loader->>Eng: create(scenario)
        Note over Eng: files and folders · processes RUNNING<br/>log entries, then "Scenario started."<br/>connections · malware event held<br/>objectives not met · empty history
        Eng-->>Loader: complete new engine
        Loader-->>Ctrl: new engine
        Ctrl->>Ctrl: replace the active<br/>engine in one step
        Ctrl-->>UI: title and description
        UI->>Eng: subscribe(refresh)
        UI->>Eng: read files, processes, log,<br/>connections, objectives
        UI-->>Student: desktop shows<br/>the new scenario
    end
```

### Figure 17 — Loading lifecycle

```mermaid
stateDiagram-v2
    direction TB
    state "No scenario" as None
    state "Validating" as Validating
    state "Building new state" as Building
    state "Active scenario" as Active
    state kept <<choice>>

    [*] --> None
    None --> Validating: scenario chosen or generated
    Active --> Validating: another scenario chosen
    Validating --> Building: validator accepts
    Building --> Active: new state complete, swapped in
    Validating --> kept: rejected
    Building --> kept: building failed
    kept --> None: no scenario was active
    kept --> Active: previous scenario kept unchanged
    Active --> Active: student action
    Active --> Building: restart from initial data
```
