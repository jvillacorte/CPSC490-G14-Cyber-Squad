# Design — NRP.ai scenario generation

> Epic: #23 · Story: #35 · Feature: #192 · Tasks: #193, #194, #195, #196, #197
> Owner: danjobo · Sprint: 4 · Status: draft
> Specification: [`../specs/ai-scenarios.md`](../specs/ai-scenarios.md), "NRP.ai scenario generation" section (FR-14 to FR-18, FR-14.1 to FR-18.4, AC1 to AC6)

## Summary

Scenario generation is the part of Cyber Sandbox that turns the student's
choices on the configuration screen into a new training scenario written by a
large language model (LLM) hosted on NRP.ai. It is designed in CPSC 490 and
implemented in CPSC 491. This document fixes where generation sits in the
architecture, the components it is built from and the interfaces between
them, the order in which they talk to each other during one generation, the
states a generation request passes through, and the decisions behind each
choice, so that implementation can start directly from it. Requirement IDs
such as FR-17.4 point to the specification, and tags such as [AC5] point to
the acceptance criteria of #35.

## 1. Context

A language model is a program that takes text in and produces text out. To
use one hosted elsewhere, an application sends an HTTP request containing
instructions, waits while the model writes an answer, and receives that answer
as text. Three properties of this exchange shape the whole design. First, it
is slow compared with everything else in the application: a request can take
tens of seconds. Second, it can fail in ways the application does not control,
because the service may be busy, unreachable, or may reject the token. Third,
the answer is untrusted. A model is asked for JSON in a particular shape, but
nothing guarantees that it complies, so the answer must be checked before the
application relies on it.

The architecture (Figure 1, [`architecture.md`](architecture.md)) already
places generation in the AI integration layer and draws an untrusted-data
boundary around it. Everything NRP.ai returns stays on the far side of that
boundary until the Pydantic validator accepts it, and only then does the
scenario loader place it into the in-memory simulation. This document
designs the inside of that layer in detail. It assigns the regeneration loop
to the scenario generator, which the architecture shows only as an arrow from
the validator back to the generator, and it adds a background worker so that
the slow request never runs on the thread that draws the window.

Generation begins when the student confirms a configuration on the
configuration screen (#33) and ends in one of two ways. Either a validated
scenario reaches the scenario loader (#37) and the simulated desktop opens, or
the student sees a message explaining what went wrong, with the choice to try
again or to play one of the local scenario fixtures that the architecture
keeps for exactly this case. The simulation itself never waits on the network:
until a validated scenario exists, nothing in the simulation core changes
(FR-17.8, FR-18.1) [AC5] [AC6].

## 2. Components and interfaces (#193)

![Figure 12: NRP.ai scenario generation components: the configuration screen sends the selected parameters to the application controller, which starts a generation worker on a background thread; inside the worker, the scenario generator reads settings, sends chat requests through the NRP.ai API adapter, and checks each answer with the Pydantic validator; the controller loads a validated scenario on the main thread.](images/nrp-generation-components.png)

*Figure 12 — NRP.ai scenario generation components. Solid arrows are calls or
data handed over; dotted arrows are signals between threads or an optional
connection. The orange dashed box runs on the background worker thread; the
green dashed box is the in-memory simulation core on the main thread.*

Figure 12 is easiest to read by following one request, starting with the
student at the lower right. The student confirms a configuration, and the configuration screen hands the
three selected parameters to the application controller. The controller does
not generate anything itself. It starts a generation worker and returns
immediately, so the window stays responsive and can show that generation is
running. Everything inside the orange box at the top then happens on the worker's
thread: the scenario generator reads the settings, builds a request, sends it
through the NRP.ai API adapter, and gives the answer to the Pydantic validator.
If the validator rejects it, the generator asks again, adding the errors. When
the generator has a validated scenario, or has given up, the worker sends a
signal back down to the controller, and from that point everything happens
on the main thread again, in the green box at the lower left: the controller either hands the scenario to the scenario
loader or tells the configuration screen to show a message.

The split between the two boxes is the most important idea in the figure.
Code on the worker thread may wait, retry and fail, but it never touches the
simulation state; code on the main thread changes the simulation but never
waits on the network. Because the loader is called only from the controller on
the main thread, the simulation engine remains the single writer of
simulation state, exactly as the architecture requires.

| Component | Layer and thread | Responsibility | Interface |
|---|---|---|---|
| Application controller | Simulation core, main thread | Starts one generation at a time, shows progress, and on the worker's signal either loads the scenario or shows the message | `start_generation(parameters)`; slots `on_generated(scenario)`, `on_failed(message)` |
| Generation worker | AI integration, background thread | Runs one call to the generator off the UI thread and reports the outcome as a Qt signal | `run()`; signals `finished(Scenario)`, `failed(str)` |
| Scenario generator | AI integration, background thread | Builds each request from the guidelines, parameters, schema and earlier errors; parses the answer; runs up to three attempts | `generate(parameters) -> Scenario`, raises `GenerationError` |
| Settings | AI integration | Reads the base URL, token, model and timeout from `prototype/.env`; reports a missing token before any request is built | `NrpSettings.from_env()`; fields `base_url`, `token`, `model`, `timeout_seconds` |
| NRP.ai API adapter | AI integration, background thread | The only component that opens a network connection. Sends one chat-completions request, applies the timeout, and turns each kind of failure into a typed error | `send(messages) -> str`, raises `GenerationError(kind)` |
| Pydantic validator | AI integration | Accepts JSON that matches the scenario schema or returns the list of errors | `validate(data) -> Scenario`, raises `ValidationError` |
| Scenario loader | Simulation core, main thread | Places a validated scenario into the simulation through the engine | `load(scenario)` |

**The scenario generator** owns the regeneration loop. On the first attempt
it builds a request from the fixed generation guidelines, the three
parameters, and the JSON Schema of the scenario model. It hands the request to
the adapter, removes a Markdown code fence from the answer if there is one,
and parses the result. If the answer is not a JSON object, or the validator
rejects it, the generator builds a new request that also lists what was
wrong, and tries again. After the third rejected attempt it stops and raises a
`GenerationError` of kind `INVALID_SCENARIO` (FR-16.1 to FR-16.3, FR-18.2,
FR-18.3) [AC2] [AC3] [AC6].

**The NRP.ai API adapter** knows nothing about scenarios. It takes a list of
chat messages, sends them to `/chat/completions` at the configured base URL
with the token in the `Authorization` header, and returns the answer text. Its
real work is classifying failures, because each one needs a different
message. A missing token is reported before any request is built, as
`NOT_CONFIGURED`; HTTP 401 and 403 become `AUTH_REJECTED`; 400 and 404 become
`MODEL_UNAVAILABLE`; 429 becomes `RATE_LIMITED`; 500 to 599 and a refused
connection become `UNAVAILABLE`; and no answer before the timeout becomes
`TIMEOUT`. The controller turns each kind into the message the specification
gives for it, and no message ever includes the token (FR-17.1 to FR-17.6,
FR-17.9) [AC5].

**The generation worker** exists only to move the slow call off the main
thread. A Qt application draws its window and handles clicks on one thread,
the main thread. If that thread spends ninety seconds waiting for NRP.ai, the
window cannot redraw, and the operating system may report the application as
not responding. The worker runs `generate` on a separate thread and reports
the outcome through Qt signals, which Qt delivers to the controller on the
main thread (FR-14.1, FR-14.3).

## 3. One generation, step by step (#194)

![Figure 13: Scenario generation sequence: the student confirms a configuration; the controller starts a background worker; the generator sends up to three requests through the adapter to NRP.ai, validating each answer and adding errors to the next attempt; a service error ends the loop at once; an accepted scenario is loaded, otherwise the configuration screen shows a message with Retry and Play local scenario.](images/nrp-generation-sequence.png)

*Figure 13 — Scenario generation sequence. Each participant is a column; time
runs downward. Numbered arrows are messages; boxes labelled loop, break and
alt show repetition, an early exit, and alternative outcomes.*

A sequence diagram shows the same components as Figure 12, but arranges them
along time instead of space. Each component is a vertical line, and each arrow
is one message, numbered in the order it happens. Solid arrows are requests;
dashed arrows are replies. The boxes group messages: a *loop* box repeats, a
*break* box leaves the loop early, and an *alt* box shows alternatives of which
exactly one happens.

Steps 1 to 5 start the work. The student confirms the configuration (1), the
screen passes the parameters to the controller (2), and the controller starts
the worker on a background thread (3) and immediately tells the screen to
show that a scenario is being generated (4). Only then does the worker call
the generator (5). By this point the student is looking at a responsive
window with a progress message, while the rest of the sequence runs out of
sight.

Steps 6 to 14 are one attempt, repeated up to three times. The generator
sends the guidelines, parameters and schema, plus any errors from the previous
attempt, to the adapter (6), which posts them to NRP.ai (7). Two things can
come back. If the service fails, it answers with an HTTP error or not at all
(8), the adapter raises a typed error (9), and the *break* box ends the loop at
once: a service failure is not something a second identical request is likely
to fix, so the generator does not retry it. Otherwise NRP.ai returns the
model's answer (10), the adapter passes the text on (11), and the generator
asks the validator to check it (12). The validator either returns a validated
scenario (13), which ends the loop, or returns the errors (14), which become
part of the next attempt's request.

Steps 15 to 21 finish the work, and the final *alt* box shows the two
possible endings. If an attempt was accepted, the generator returns the
scenario to the worker (15), the worker signals the controller (16), the
controller hands the scenario to the loader (17), and the student sees the
simulated desktop open (18). If a service error ended the loop, or all three
attempts were rejected, the generator reports the failure (19), the worker
signals it (20), and the configuration screen shows the matching message with
buttons to retry or to play a local scenario (21). In both endings the
student's configuration is kept, so retrying needs only one click
(FR-14 to FR-18) [AC1] [AC5] [AC6].

This sequence refines the scenario sequence of Figure 5
([`scenario-sequence.md`](scenario-sequence.md)), which shows the whole
scenario lifecycle from configuration to the after-action report in one pass.
Figure 13 zooms into the single step "scenario generator creates scenario and
payload" and shows what happens inside it, including the regeneration and
failure paths that Figure 5 leaves out.

## 4. The life of a generation request (#195)

![Figure 14: Generation request lifecycle: from Idle, a confirmed configuration moves to Building request, then Waiting for NRP.ai, then Validating; an accepted scenario is Loaded; a rejected or malformed answer moves to Rejected, which returns to Building request while fewer than three attempts are used and otherwise goes to Failed; any service error, or a missing token, also goes to Failed, which returns to Idle after the message is shown.](images/nrp-generation-states.png)

*Figure 14 — Generation request lifecycle. Each rounded box is a state of one
generation request; each arrow is labelled with the event that causes the
change.*

A state diagram describes one thing, here a single generation request, by
listing the situations it can be in and the events that move it from one to
the next. Where Figure 13 follows one particular run, Figure 14 shows every
run at once, which makes it the clearest place to check that no failure is
left without a way out.

A request starts in *Idle*. When the student confirms a valid configuration,
it moves to *Building request* for its first attempt, then to *Waiting for
NRP.ai* once the request is sent. When an answer arrives, the request moves to
*Validating*. From there the happy path ends in *Loaded*: the validator
accepts the scenario, and the scenario loader opens the desktop.

The other arrows are the failure paths, and they are the reason for the
diagram. From *Validating*, a rejected or malformed answer moves the request
to *Rejected*. *Rejected* has two exits: while fewer than three attempts have
been used, the request goes back to *Building request*, this time with the
validation errors added; after the third rejection it goes to *Failed*. A
request can also reach *Failed* directly. From *Waiting for NRP.ai*, any
service error, whether a rejected token, an unavailable model, a busy service,
a server error, an unreachable host or a timeout, leads straight there. From
*Idle*, confirming a configuration when no token is configured leads there
without any request being sent (FR-17.1 to FR-17.7, FR-18.2, FR-18.3) [AC5].

Every path into *Failed* leads to the same place: the message is shown and
the request returns to *Idle*. Nothing on the way changes the simulation, so a
scenario the student was already playing is exactly as it was. From *Idle*
the student can retry, which starts again at attempt 1, or leave generation
and play a local scenario. Because every state has a way back to *Idle* or on
to *Loaded*, no failure can leave the application stuck (FR-17.8, NFR-5)
[AC5].

## 5. Key decisions (#196)

| Decision | Options considered | Choice | Why |
|---|---|---|---|
| How the adapter makes HTTP requests | Python's standard library (`urllib.request`), as the existing Ollama spike does; the `openai` client library; `httpx` or `requests` | Standard library | Generation needs one endpoint and one request shape, which the standard library handles without adding a dependency; the existing spike already uses it, so the code path is proven |
| How the model is made to produce scenario JSON | Put the schema in the prompt and rely on our own validator; ask the service for its structured-output mode | Schema in the prompt, our validator decides | We have not confirmed which NRP-hosted models support a structured-output mode, and the catalog changes; the validator is required anyway (NFR-2), so it is the real guarantee either way |
| Where the request runs | On the main thread, blocking the window; on a Qt background worker; with `asyncio` | Qt background worker | A request can take up to the timeout; blocking would freeze the window, and combining `asyncio` with the Qt event loop would need an extra library, while Qt's own worker threads and signals need none |
| How many times to try, and when | Regenerate without limit; never regenerate; regenerate up to three attempts; also retry service errors automatically | Up to three attempts for rejected or malformed answers; service errors are not retried automatically | Three attempts bound the student's wait, match the spike, and follow the architecture's decision to regenerate; repeating a request to a service that is down, busy or rejecting the token rarely helps and adds load to a shared service, so the student chooses when to retry |
| What a regeneration request contains | Resend the same request; resend it with the validation errors added | Add the validation errors | Matches the architecture's "rejected + errors" arrow, and gives the model the information it needs to correct its answer instead of guessing again |
| Where the model name lives | Fixed in the code; in `prototype/.env` | In `prototype/.env` | NRP adds and retires models over time, so a fixed name would eventually break; a setting can be changed without a code change |
| What happens to the local Ollama spike | Remove it; keep it as a separate client; point the same adapter at Ollama's OpenAI-compatible endpoint | Same adapter, different base URL | Ollama serves the same chat-completions API at `http://localhost:11434/v1` and ignores the token, so developers can tune prompts offline and without an NRP token through exactly the code path that runs against NRP.ai |

The decision that most shapes the design is the third one, running the
request on a background worker. It is what splits the components into the two
boxes of Figure 12, and it is what makes the other decisions safe: retrying,
waiting for a timeout and showing progress are only acceptable because the
window keeps responding while they happen. A blocking call would have been
simpler to write, but it would have turned every slow answer from NRP.ai into
a frozen application, which is exactly the failure the fail-safe requirement
(NFR-5) rules out.

## 6. Not designed yet (#197)

Scenario generation is specified and designed in CPSC 490 and implemented in
CPSC 491. The following parts are deliberately left open:

- **Implementation and tests.** The components above are designed but not
  built; the acceptance criteria in the specification name the tests planned
  for CPSC 491, all of which run against a fake service.
- **The default model.** Which NRP-hosted model produces valid scenarios most
  reliably can only be measured with a token, so the team chooses it at the
  start of implementation and records it in `.env.example` as a suggestion.
- **Prompt tuning for variety.** Objective 2.9 (#41) requires distinct
  scenarios from identical parameters. Whether that needs changes to the
  guidelines or to request settings such as temperature depends on test
  results that do not exist yet.
- **Cancelling a request.** A cancel button would let the student stop a slow
  request before the timeout. It needs a way to abandon a running worker
  safely and is deferred until the basic flow works.
- **Streaming answers.** Showing the answer as it arrives would not help the
  student, because a partial scenario cannot be validated, so requests return
  one complete answer.
- **Usage limits.** Any per-token request limits NRP applies are not known
  yet; FR-17.5 handles a busy response, but planning around a quota waits until
  the team has a token.
- **Hints and after-action reports.** The hint panel (#40) and the
  after-action report (#39) will reuse the NRP.ai API adapter, but their
  prompts, and what they may include from the action log, are designed under
  those objectives.

## Mermaid source

### Figure 12 — Components

```mermaid
flowchart TB
    Student([Student])

    subgraph UI["Presentation layer — PySide6"]
        Config["Scenario configuration screen<br/>#33"]
    end

    subgraph CORE["Simulation core — main thread, in memory only"]
        Controller["Application controller<br/>starts generation · receives the result"]
        Loader["Scenario loader<br/>#37"]
        Engine["Simulation engine<br/>only writer of state"]
    end

    subgraph AI["AI integration — background worker thread"]
        direction TB
        Worker["Generation worker<br/>runs one request off the UI thread"]
        Generator["Scenario generator<br/>builds requests · up to 3 attempts"]
        Settings[("Settings<br/>read from prototype/.env")]
        Adapter["NRP.ai API adapter<br/>the only network access"]
        Validator{"Pydantic validator<br/>#36"}
    end

    NRP([NRP.ai LLM service])
    Ollama([Local Ollama server<br/>development only])

    Student -->|confirm configuration| Config
    Config -->|selected parameters| Controller
    Controller -->|start generation| Worker
    Worker -->|generate parameters| Generator
    Generator -->|read| Settings
    Generator -->|chat request| Adapter
    Adapter <-->|HTTPS · Bearer token| NRP
    Adapter -.->|same API, other base URL| Ollama
    Adapter -->|answer text or typed error| Generator
    Generator -->|candidate JSON| Validator
    Validator -->|accepted scenario or errors| Generator
    Generator -->|validated scenario or failure| Worker
    Worker -.->|finished or failed signal| Controller
    Controller -->|validated scenario| Loader
    Loader -->|initial state| Engine
    Controller -->|progress · error message| Config

    classDef external fill:#fff4e5,stroke:#b54708,color:#111111
    classDef store fill:#eef4ff,stroke:#3557b7,color:#111111
    class NRP,Ollama external
    class Settings store
    style CORE stroke:#1a7f37,stroke-width:2px,stroke-dasharray:8 4
    style AI stroke:#b54708,stroke-width:2px,stroke-dasharray:8 4
```

### Figure 13 — Generation sequence

```mermaid
sequenceDiagram
    autonumber
    actor Student
    participant Config as Configuration<br/>screen
    participant Ctrl as Application<br/>controller
    participant Worker as Generation<br/>worker
    participant Gen as Scenario<br/>generator
    participant Adapter as NRP.ai<br/>API adapter
    participant NRP as NRP.ai
    participant Val as Pydantic<br/>validator
    participant Loader as Scenario<br/>loader

    Student->>Config: confirm malware type,<br/>difficulty, attack path
    Config->>Ctrl: start_generation<br/>(parameters)
    Ctrl->>Worker: start on a<br/>background thread
    Ctrl-->>Config: show "Generating<br/>scenario…"
    Worker->>Gen: generate(parameters)
    loop up to 3 attempts, until a scenario is accepted
        Gen->>Adapter: send(guidelines, parameters,<br/>schema, earlier errors)
        Adapter->>NRP: POST /chat/completions<br/>with Bearer token
        break service error
            NRP-->>Adapter: 401/403, 404, 429, 5xx,<br/>or no answer before timeout
            Adapter-->>Gen: GenerationError(kind)
        end
        NRP-->>Adapter: choices[0].<br/>message.content
        Adapter-->>Gen: answer text
        Gen->>Val: validate(candidate JSON)
        alt accepted
            Val-->>Gen: validated<br/>Scenario
        else rejected or malformed
            Val-->>Gen: validation errors,<br/>added to next attempt
        end
    end
    alt a scenario was accepted
        Gen-->>Worker: validated<br/>Scenario
        Worker-->>Ctrl: finished(scenario)
        Ctrl->>Loader: load(scenario)
        Loader-->>Student: simulated desktop opens
    else service error, or third attempt rejected
        Gen-->>Worker: failure with<br/>its message
        Worker-->>Ctrl: failed(message)
        Ctrl-->>Config: show message, Retry,<br/>Play local scenario
    end
```

### Figure 14 — Request lifecycle

```mermaid
stateDiagram-v2
    direction TB
    state "Idle" as Idle
    state "Building request" as Building
    state "Waiting for NRP.ai" as Waiting
    state "Validating" as Validating
    state "Rejected" as Rejected
    state "Failed" as Failed
    state "Loaded" as Loaded

    [*] --> Idle
    Idle --> Building: valid configuration confirmed (attempt 1)
    Idle --> Failed: confirmed, but no token configured
    Building --> Waiting: request sent
    Waiting --> Validating: answer received
    Waiting --> Failed: token rejected · model unavailable · busy · server error · unreachable · timeout
    Validating --> Loaded: validator accepts
    Validating --> Rejected: validator rejects or answer malformed
    Rejected --> Building: fewer than 3 attempts used (errors added)
    Rejected --> Failed: third attempt rejected
    Failed --> Idle: message shown · active scenario unchanged
    Loaded --> [*]: scenario loader opens the desktop
    note right of Failed
        Retry starts again at attempt 1.
        Play local scenario leaves generation.
    end note
```
