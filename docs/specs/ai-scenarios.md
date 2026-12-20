# Specification — AI-assisted scenarios and feedback

> Epic: #23 · Stories: #33, #34, #35, #36, #37, #38, #39, #40, #41
> Owner: jvillacorte · Sprint: 2 · Status: draft

*Task: Create Requirements List for Goal 2 (#47). Requirement from the issue:
"Convert our objectives into list of functional requirements". Each requirement
traces to an objective in proposal §2.*

## Scope

**In scope.** AI-assisted mechanics for configuring, generating, validating,
loading, and evaluating cybersecurity training scenarios (Goal 2, epic #23):

- scenario configuration interface (#33);
- structured scenario schema (#34);
- NRP.ai / LLM integration (#35);
- Pydantic validation, with valid and invalid test expectations (#36);
- scenario loader into simulated desktop elements (#37);
- chronological action logging with per-attempt history (#38);
- AI-assisted after-action report (#39);
- optional contextual hint system (#40);
- scenario variability testing (#41).

AI-generated content is treated as structured data only. It is never executed
as Python code, shell commands, malware, or direct operating-system operations.

**Out of scope.** The internal implementation of the simulated desktop, virtual
file system, simulated processes, system logs, and simulated network activity
(Goal 1, `docs/specs/training-environment.md`); unrestricted AI-generated code
execution; autonomous incident response; automatic modification of the
simulated environment based solely on a hint or AI response.

## Functional requirements

Written in EARS form — "when <trigger>, the system shall <response>".

| ID | Requirement | Objective |
|---|---|---|
| FR-1 | When the user opens the scenario configuration interface, the system shall display options for malware type, difficulty level, and attack path. | #33 |
| FR-2 | When the user selects a difficulty level, the system shall allow selection of easy, medium, or hard. | #33 |
| FR-3 | When the user selects a malware type, the system shall display the available supported malware categories. | #33 |
| FR-4 | When the user selects an attack path, the system shall record the selected attack path. | #33 |
| FR-5 | When the user confirms a scenario configuration, the system shall collect the selected parameters for scenario generation. | #33 |
| FR-6 | When required scenario parameters are missing or unsupported, the system shall prevent scenario generation and display an appropriate message. | #33 |
| FR-7 | When a scenario is represented using the defined schema, it shall include structures for simulated files, processes, system logs, network activity, and incident-response objectives. | #34 |
| FR-8 | When simulated file data is represented in the scenario schema, the schema shall define the required file properties. | #34 |
| FR-9 | When simulated process data is represented in the scenario schema, the schema shall define the required process properties. | #34 |
| FR-10 | When system log data is represented in the scenario schema, the schema shall include timestamps, event types, and event descriptions. | #34 |
| FR-11 | When network activity is represented in the scenario schema, the schema shall include source and destination addresses, ports, and connection status. | #34 |
| FR-12 | When incident-response objectives are represented in the scenario schema, the schema shall describe the expected user actions or conditions for scenario completion. | #34 |
| FR-13 | When the scenario schema is documented, the documentation shall include at least one structurally valid example scenario. | #34 |
| FR-14 | When the user submits a valid scenario configuration, the system shall send the selected parameters to the configured LLM service through the NRP.ai integration. | #35 |
| FR-15 | When the LLM receives scenario parameters, the system shall request structured cybersecurity scenario data according to the predefined generation guidelines. | #35 |
| FR-16 | When the LLM successfully generates a response, the system shall receive structured scenario data for validation. | #35 |
| FR-17 | When the LLM service is unavailable or returns an error, the system shall display an appropriate error message without crashing the application. | #35 |
| FR-18 | When the LLM returns scenario data, the system shall pass the data to the validation component before loading it into the simulation. | #35, #36 |
| FR-19 | When generated scenario data matches the defined schema and constraints, the Pydantic validation component shall accept the data for scenario loading. | #36 |
| FR-20 | When required scenario fields are missing, the Pydantic validation component shall reject the generated data. | #36 |
| FR-21 | When scenario fields contain invalid data types, the Pydantic validation component shall reject the generated data. | #36 |
| FR-22 | When scenario fields contain unsupported values, the Pydantic validation component shall reject the generated data. | #36 |
| FR-23 | When scenario data violates predefined constraints, the validation component shall reject the data and report the validation errors. | #36 |
| FR-24 | When scenario validation fails, the system shall prevent the invalid scenario from being loaded into the simulated environment. | #36, #37 |
| FR-25 | When validation tests are executed, the system shall correctly accept at least three valid test scenarios and reject at least three invalid test scenarios. | #36 |
| FR-26 | When a validated scenario is loaded, the system shall initialize the simulated file system using the scenario's file data. | #37 |
| FR-27 | When a validated scenario is loaded, the system shall populate the simulated process manager using the scenario's process data. | #37 |
| FR-28 | When a validated scenario is loaded, the system shall populate the system log viewer using the scenario's defined events. | #37 |
| FR-29 | When a validated scenario is loaded, the system shall populate the network activity viewer using the scenario's defined connections. | #37 |
| FR-30 | When a validated scenario is loaded, the system shall initialize the incident-response objectives associated with that scenario. | #37 |
| FR-31 | When invalid or unvalidated scenario data is provided, the system shall reject the loading request. | #37 |
| FR-32 | When a scenario is successfully loaded, the system shall allow users to interact with its simulated elements. | #37 |
| FR-33 | When a user performs an investigation action, the system shall record the action in the active scenario history. | #38 |
| FR-34 | When a user performs an incident-response action, the system shall record the action in the active scenario history. | #38 |
| FR-35 | When an action is recorded, the system shall include a timestamp, action type, and relevant simulated target. | #38 |
| FR-36 | When multiple actions are recorded, the system shall maintain their chronological order. | #38 |
| FR-37 | When a scenario is completed, the system shall make the recorded action history available for after-action reporting. | #38, #39 |
| FR-38 | When a new scenario attempt begins, the system shall maintain a separate action history for that attempt. | #38 |
| FR-39 | When a training scenario is completed, the system shall allow the user to generate an after-action report. | #39 |
| FR-40 | When an after-action report is generated, the system shall include a summary of the simulated malware incident. | #39 |
| FR-41 | When an after-action report is generated, the system shall summarize the user's recorded investigation and incident-response actions. | #39 |
| FR-42 | When user actions are evaluated, the system shall compare them against the scenario's defined incident-response objectives. | #39 |
| FR-43 | When a user misses or incorrectly performs a required response action, the after-action report shall identify the issue and provide an explanation. | #39 |
| FR-44 | When an after-action report is generated, the system shall provide recommendations for alternative or improved incident-response procedures. | #39 |
| FR-45 | When the LLM generates feedback, the system shall use the active scenario information and recorded user actions as the basis for its evaluation. | #39 |
| FR-46 | When a training scenario is active, the system shall provide an option for the user to request a hint. | #40 |
| FR-47 | When the user requests a hint, the system shall generate guidance based on the current scenario and available investigation information. | #40 |
| FR-48 | When a hint is generated, the system shall display it within the application interface. | #40 |
| FR-49 | When a hint is requested, the system shall not automatically complete incident-response objectives or modify the simulated environment. | #40 |
| FR-50 | When the user requests a hint, the system shall provide guidance relevant to the active scenario rather than unrelated cybersecurity information. | #40 |
| FR-51 | When no scenario is active, the system shall prevent scenario-specific hint requests. | #40 |
| FR-52 | When identical input parameters are submitted three times, the system shall generate three structurally valid scenarios. | #41 |
| FR-53 | When the three scenarios generated from identical parameters are compared, the system shall identify distinguishable differences in scenario content, such as files, processes, logs, network activity, or incident-response objectives. | #41 |
| FR-54 | When three additional scenarios are generated using different input parameters, the system shall produce valid scenarios reflecting their respective configurations. | #41 |
| FR-55 | When each generated scenario is tested, the system shall verify that it passes the defined Pydantic validation requirements. | #41, #36 |
| FR-56 | When scenario variability testing is completed, the test results shall document the input parameters, validation results, and observed differences for all six scenarios. | #41 |
| FR-57 | When a generated scenario fails validation, the test shall record the failure rather than counting the scenario as a successful result. | #41 |

## NRP.ai scenario generation (Objective 2.3, #35)

This section details the requirements for generating a training scenario
through NRP.ai. It defines what one generation request contains, how the
application is configured to reach the service, what counts as a usable
response, how each kind of failure is handled, and how the generated data is
handed to validation. NRP.ai output is treated as untrusted data from the
moment it arrives: it is never executed, and it reaches the simulation only
after the Pydantic validator accepts it (NFR-1, NFR-2).

### Request, configuration and response contract

**The service.** The National Research Platform (NRP) hosts open-weight
language models behind an API that follows the OpenAI chat-completions
format, at `https://ellm.nrp-nautilus.io/v1`
([NRP API access](https://nrp-portal.pages.dev/documentation/userdocs/ai/llm-managed/api-access)).
Each request is authenticated with a personal token sent as an
`Authorization: Bearer` header. A token is created at `nrp.ai/llmtoken` by a
member of an NRP namespace that has LLM access enabled. NRP adds and retires
models over time, so the model is a configuration value rather than part of
the code, and the list of models available to a token can be read from the
service's `/models` endpoint. Scenarios are requested through the
`/chat/completions` endpoint without streaming, so each request returns one
complete answer.

**Configuration.** The application reads four values from the `prototype/.env`
file, which is excluded from version control. Only placeholder values appear
in `.env.example`, so no token is ever committed (NFR-4).

| Variable | Meaning | Default |
|---|---|---|
| `NRP_BASE_URL` | Base address of the OpenAI-compatible API | `https://ellm.nrp-nautilus.io/v1` |
| `NRP_API_TOKEN` | The developer's personal NRP token | none; generation is unavailable without it |
| `NRP_MODEL` | Name of the model to use, as listed by the `/models` endpoint | none; chosen by the team once a token exists |
| `NRP_TIMEOUT_SECONDS` | How long one request may wait for an answer | 90 |

**What a request contains.** Each request is one chat-completions call with
two messages. The first, the *system message*, holds the generation
guidelines: they are the same for every request, so every scenario is
produced under the same rules. The second, the *user message*, holds what
changes from one request to the next.

| Part | Contents | Why it is there |
|---|---|---|
| Generation guidelines (system message) | The scenario must be fictional and suitable for beginners; addresses must come from the reserved documentation ranges; files, processes, connections and the malware event must tell one consistent investigation story; the answer must be a single JSON object and nothing else; no executable code, commands or real malware | Fixes the rules every generated scenario follows (AC2) |
| Selected parameters (user message) | Malware type, difficulty and attack path chosen on the configuration screen (#33), as named fields | Makes the scenario reflect the student's choices (AC1, AC4) |
| Scenario schema (user message) | The JSON Schema of the scenario model (#34), produced from the Pydantic model so it always matches what the validator checks | Tells the model exactly which fields and value types to produce (AC3) |
| Validation errors (user message, regeneration only) | The list of errors the validator reported for the previous attempt | Gives the model the information it needs to correct a rejected scenario (FR-18.2) |

**What a request never contains.** The token travels only in the
authorization header and never in a message. A request carries no student
name or account, no file paths, user names, host names or other details of
the computer running the application, and no action log or earlier scenario.
Only the three parameters, the guidelines and the schema leave the
application (NFR-4).

**What counts as a usable response.** A successful answer carries the model's
reply in the content of its first choice (`choices[0].message.content`).
Models sometimes wrap JSON in a Markdown code fence, so a surrounding
` ```json ` fence is removed before the content is read. The content is
usable when it parses as a single JSON object. An answer with no choices,
empty content, or content that is not a JSON object is *malformed*; it is
treated like a scenario the validator rejected, so the application asks
again within the attempt limit (FR-17.7). A usable response is still only a
candidate scenario: whether it is accepted is decided by the validator, not by
this contract.

### Detailed requirements

FR-14 to FR-18 state what NRP.ai generation must do at the level of the whole
AI pipeline. The requirements below break each one into behaviors that can be
implemented and tested separately in CPSC 491. Each is written in the form
"when <trigger>, the system shall <response>" and traces to its parent
requirement and to an acceptance criterion of #35.

**Sending the configuration (FR-14).** Generation starts when the student
confirms a valid configuration, and it can take tens of seconds. The request
therefore runs in the background, so the window keeps responding and the
student can see that work is in progress. Only one request runs at a time,
which keeps a double click from sending the same request twice.

| ID | Requirement | Traces to |
|---|---|---|
| FR-14.1 | When the user confirms a valid scenario configuration, the system shall start one generation request on a background worker and keep the application window responsive. | FR-14, AC1 |
| FR-14.2 | When a generation request is sent, the system shall include the selected malware type, difficulty and attack path as named fields of the user message. | FR-14, AC1, AC4 |
| FR-14.3 | While a generation request is in progress, the system shall show that generation is running and shall not start a second request. | FR-14, NFR-5 |
| FR-14.4 | When a generation request is sent, the system shall send it to the configured base URL and model, authenticated with the configured token. | FR-14, AC1 |

**Following the generation guidelines (FR-15).** The guidelines are what make
generated scenarios safe and consistent, so they are fixed text, not
something the model or the student can change. Only the parameters differ
between requests, which is what makes AC4 testable: two requests with
different parameters differ only in those values.

| ID | Requirement | Traces to |
|---|---|---|
| FR-15.1 | When a generation request is built, the system shall include the predefined generation guidelines as the system message. | FR-15, AC2 |
| FR-15.2 | When a generation request is built, the system shall include the JSON Schema of the scenario model and instruct the model to return only a JSON object matching it. | FR-15, AC2, AC3 |
| FR-15.3 | When requests are built from different supported parameter values, the system shall produce requests whose parameter fields contain those values and whose guidelines and schema are identical. | FR-15, AC4 |
| FR-15.4 | When a generation request is built, the system shall not place the token, any student identity, or any information about the host computer in the request content. | FR-15, NFR-4 |

**Receiving structured data (FR-16).** A successful answer is reduced to one
JSON object before anything else looks at it. That object is passed on as
data; nothing in it is ever run.

| ID | Requirement | Traces to |
|---|---|---|
| FR-16.1 | When NRP.ai returns a successful answer, the system shall read the content of its first choice as the candidate scenario. | FR-16, AC3 |
| FR-16.2 | When the content is wrapped in a Markdown code fence, the system shall remove the fence before parsing it. | FR-16, AC3 |
| FR-16.3 | When the content parses as a single JSON object, the system shall pass it on as raw scenario data without executing or interpreting any part of it. | FR-16, AC3, NFR-1 |

**Handling failures (FR-17).** Each way a request can fail has its own
message, so the student knows whether to wait, retry, or tell whoever set up
the token. Every failure ends the same way: the application keeps running,
any active scenario stays as it was, the configuration screen keeps the
student's choices, and the student can retry or play a local scenario
instead. Service errors are not retried automatically; the student decides,
which avoids sending repeated requests to a shared service that is already
struggling.

| ID | Requirement | Traces to |
|---|---|---|
| FR-17.1 | When no token is configured, the system shall not send a request and shall display "NRP.ai is not configured. Add NRP_API_TOKEN to prototype/.env, or play a local scenario." | FR-17, AC5, NFR-5 |
| FR-17.2 | When NRP.ai rejects the token (HTTP 401 or 403), the system shall display "NRP.ai rejected the access token. Check NRP_API_TOKEN in prototype/.env." | FR-17, AC5 |
| FR-17.3 | When no answer arrives within the configured timeout, the system shall stop waiting and display "NRP.ai did not respond in time. Try again." | FR-17, AC5 |
| FR-17.4 | When NRP.ai cannot be reached or returns a server error (HTTP 500–599), the system shall display "NRP.ai is unavailable right now. Try again later, or play a local scenario." | FR-17, AC5 |
| FR-17.5 | When NRP.ai reports too many requests (HTTP 429), the system shall display "NRP.ai is busy. Wait a moment and try again." | FR-17, AC5 |
| FR-17.6 | When NRP.ai reports that the configured model does not exist or the request is invalid (HTTP 400 or 404), the system shall display "The configured NRP.ai model is not available. Check NRP_MODEL in prototype/.env." | FR-17, AC5 |
| FR-17.7 | When an answer is malformed (no choices, empty content, or content that is not a JSON object), the system shall treat it as a rejected attempt under FR-18.2. | FR-17, AC5 |
| FR-17.8 | When any failure in FR-17.1 to FR-17.7 ends generation, the system shall not crash, shall leave any active scenario unchanged, shall keep the selected parameters, and shall offer to retry or to play a local scenario. | FR-17, AC5, NFR-5 |
| FR-17.9 | When an error is displayed or recorded, the system shall not include the token in the message. | FR-17, NFR-4 |

**Handing the data to validation (FR-18).** Validation is the gate between
untrusted AI output and the simulation. A rejected scenario is regenerated
automatically, as the architecture decided, but only a limited number of
times, so a model that cannot produce a valid scenario does not keep the
student waiting indefinitely.

| ID | Requirement | Traces to |
|---|---|---|
| FR-18.1 | When raw scenario data is received, the system shall pass it to the Pydantic validator, and nothing shall be loaded into the simulation before the validator accepts it. | FR-18, AC6, NFR-2 |
| FR-18.2 | When the validator rejects a scenario, or an answer is malformed, the system shall send a new request that includes the validation errors, up to three attempts in total for one confirmed configuration. | FR-18, NFR-5 |
| FR-18.3 | When the third attempt is rejected, the system shall stop and display "A valid scenario could not be generated. Try again, or play a local scenario." | FR-18, NFR-5 |
| FR-18.4 | When the validator accepts a scenario, the system shall pass the validated scenario to the scenario loader (#37). | FR-18, AC6 |

### Acceptance criteria

NRP.ai scenario generation is complete when every criterion below is met.
Each one is copied from story #35 without rewording, followed by a concrete
check that someone who did not write the requirement can perform, and the
verification method planned for implementation in CPSC 491. The automated
tests replace NRP.ai with a fake service that returns prepared answers and
errors, so they run in CI with no token and no network access. One manual
check exercises the live service.

| # | Acceptance criterion (from #35) | How to check it | Planned verification |
|---|---|---|---|
| AC1 | When the user submits a valid scenario configuration, the system shall send the selected parameters to the configured LLM service. | Submit a configuration to the fake service and confirm exactly one request arrived at the configured base URL, with the configured model and token, containing the three selected parameters (FR-14.1, FR-14.2, FR-14.4). | Automated test: `test_ac1_sends_selected_parameters` |
| AC2 | When the LLM receives scenario parameters, the system shall request a scenario following predefined generation guidelines. | Inspect the request the fake service received and confirm its system message is the predefined guidelines text and its user message contains the scenario schema (FR-15.1, FR-15.2). | Automated test: `test_ac2_request_uses_generation_guidelines` |
| AC3 | When the LLM successfully generates a response, the system shall receive structured scenario data. | Have the fake service return a valid scenario as plain JSON and again inside a code fence, and confirm both produce the same JSON object (FR-16.1 to FR-16.3). | Automated test: `test_ac3_receives_structured_scenario_data` |
| AC4 | When different supported parameters are submitted, the system shall include the corresponding values in the generation request. | Submit two configurations that differ in malware type, difficulty and attack path, and confirm the two requests differ only in those values (FR-15.3). | Automated test: `test_ac4_parameters_reach_the_request` |
| AC5 | When the LLM service is unavailable or returns an error, the system shall display an appropriate error message without crashing. | For each failure in FR-17.1 to FR-17.6, make the fake service (or the missing token) produce it, and confirm the matching message is shown, the application is still running, an active scenario is unchanged, and the token appears in no message (FR-17.1 to FR-17.9). | Automated test: `test_ac5_service_errors_show_message_without_crash`, one case per failure; manual check of the message display |
| AC6 | When the LLM returns a response, the system shall pass the generated data to the scenario validation component before loading it into the simulation. | Have the fake service return an invalid scenario three times and confirm the validator was called each time, nothing was loaded, and the final message appears; then return a valid scenario and confirm the loader receives the validated scenario (FR-18.1 to FR-18.4). | Automated test: `test_ac6_validates_before_loading` |

**Manual check with the live service.** With a real token in `prototype/.env`,
start the application from a clean clone as the prototype README describes,
confirm a configuration, and confirm a scenario loads, or a validation message
appears, without the window freezing. This check is run by hand because the
tests must not depend on a token or on NRP.ai being available.

AC2 to AC5 can be verified with the fake service alone. AC1 is triggered from
the configuration screen (#33); until that screen exists, the tests supply the
parameters directly, which tests the request but not the screen. AC6 relies on
the Pydantic validator (#36) and the scenario loader (#37), both of which
already exist for local scenario files.

## Scenario loader (Objective 2.5, #37)

This section details the requirements for the scenario loader, the component
that turns a validated scenario into the simulated desktop the student
investigates. It defines which part of a scenario becomes which desktop
element and in what initial state, which checks a scenario must pass before
anything is loaded, how a new scenario replaces one that is already active,
and what the student can do once loading is finished. The loader is the last
step of the untrusted-data path: generated scenarios, local fixtures and the
built-in sample all reach it only through the Pydantic validator, and it
changes nothing unless the whole scenario is valid (NFR-2, NFR-3).

### From scenario data to the simulated desktop

A scenario is one JSON document describing an incident: the files on the
simulated computer, the programs running on it, what its logs already
recorded, its network connections, a scripted malware event, and the
objectives the student must complete. Loading means creating the in-memory
state of each desktop tool from that document. The table lists every part of
a scenario, the desktop element it populates, and the state that element
starts in.

| Scenario part | Populates | Initial state after loading | Prototype today |
|---|---|---|---|
| `files` (path, contents) | Virtual file system and file explorer (#25) | Every file at its path with its contents; every parent folder exists; created and modified times set to the load time | Loaded |
| `processes` (PID, name, description, suspicious flag) | Process manager (#26) | Every process RUNNING | Loaded |
| Scenario log entries (SYSTEM_LOG_ENTRY) | System log viewer (#27) | Every entry in time order, before a generated "Scenario started." entry | Not yet: the scenario format has no log entries, so the log starts with only the generated entry |
| `connections` (addresses, ports, protocol, status, owning PID) | Network activity viewer (#28) | Every connection in the status the scenario gives it | Loaded |
| `malware_event` (process, connection, description) | Malware behavior engine (#29) | Held, not applied; it appears in the process manager, network viewer and log only when the event runs | Loaded |
| Incident-response objectives (IR_OBJECTIVE) | Objective evaluator and objective list (#31, #32) | Every objective in its order, marked not met | Not yet: the scenario format has no objectives |
| `title`, `description` | Scenario header | Shown above the desktop | Loaded |

**Scenario log entries.** The system log a student opens should already show
what happened before they arrived, such as a login, a download or a service
starting, because reading that history is part of the investigation. Each
entry follows the SYSTEM_LOG_ENTRY entity of the data model (Figure 4,
`docs/design/data-model.md`): a source, a level, a message, and a time. The
time is written as an offset before the scenario starts, for example "720
seconds before start", rather than as a calendar date, so the same scenario
reads naturally whenever it is played. While the scenario runs, the sandbox
adds its own entries for the student's actions and the malware event, as it
does today.

**Objectives.** Each objective follows the IR_OBJECTIVE entity of the data
model: an identifier, its position in the recommended order, a title, a
description, and the condition that completes it. The loader only creates
the objectives and marks them not met; deciding when one is met belongs to
the objective evaluator (#31, #32). The final field names of log entries and
objectives in the scenario JSON are set by the scenario schema (#34); this
section fixes what the loader does with them.

**Cross-references.** Some mistakes are visible only by comparing parts of a
scenario with each other. The validator rejects a scenario in which two
files share a path, a path is both a file and a folder, two processes share
a PID (including the malware event's process), two connections share an ID,
an initial connection names a process that does not exist, the malware
event's connection does not belong to its own process, two objectives share
an identifier, or a log entry is timed after the scenario starts. The first
six checks exist in the prototype today; the last two arrive with log entries
and objectives.

### Detailed requirements

FR-24 and FR-26 to FR-32 state what loading must do at the level of the whole
AI pipeline. The requirements below break each one into behaviors that can be
implemented and tested separately. Each is written in the form "when
<trigger>, the system shall <response>" and traces to its parent requirement
and to an acceptance criterion of #37.

**Rejecting invalid data (FR-24, FR-31).** Loading starts with a gate. Data
that has not passed validation never reaches the simulation, whether it came
from NRP.ai, a local file or the sample, and a rejected scenario never
disturbs the scenario the student was already playing. The student is told
why the scenario was rejected, in a message that names the problem.

| ID | Requirement | Traces to |
|---|---|---|
| FR-31.1 | When the loader receives scenario data that has not been validated, the system shall validate it first and load it only if validation succeeds. | FR-31, AC6, NFR-2 |
| FR-31.2 | When scenario data fails validation, including any cross-reference check, the system shall reject the loading request and display the validation errors. | FR-24, FR-31, AC6 |
| FR-31.3 | When a scenario file cannot be read (missing, unreadable, or not UTF-8 text), the system shall reject the loading request and display a read error. | FR-31, AC6 |
| FR-31.4 | When a loading request is rejected, the system shall leave any active scenario, its desktop state and its action history unchanged. | FR-24, FR-31, AC6, NFR-3 |

**Building the simulated desktop (FR-26 to FR-30).** Each desktop tool gets
its starting data from one part of the scenario. All of them are built
together, from the same validated scenario, so the file explorer, process
manager, log viewer and network viewer always describe the same incident.

| ID | Requirement | Traces to |
|---|---|---|
| FR-26.1 | When a validated scenario is loaded, the system shall create every scenario file at its path with its contents, create every parent folder, and set each file's created and modified times to the load time. | FR-26, AC1 |
| FR-27.1 | When a validated scenario is loaded, the system shall add every scenario process to the process manager in the RUNNING state with its PID, name and description. | FR-27, AC2 |
| FR-28.1 | When a validated scenario is loaded, the system shall add every scenario log entry to the system log viewer in time order, timed at the load time minus the entry's offset. | FR-28, AC3 |
| FR-28.2 | When a validated scenario is loaded, the system shall add a "Scenario started." entry after the scenario's own entries, and add later entries as the scenario runs. | FR-28, AC3, NFR-6 |
| FR-29.1 | When a validated scenario is loaded, the system shall add every scenario connection to the network activity viewer with its addresses, ports, protocol, status and owning process. | FR-29, AC4 |
| FR-29.2 | When a validated scenario contains a scripted malware event, the system shall hold the event without applying it, so that its process, connection and log entry appear only when the event runs. | FR-27, FR-29, #29 |
| FR-30.1 | When a validated scenario is loaded, the system shall create every scenario objective in its order and mark each one not met. | FR-30, AC5 |
| FR-30.2 | When a validated scenario is loaded, the system shall start a new, empty action history for the attempt. | FR-30, NFR-6, #38 |

**Loading all or nothing (FR-24, FR-31).** A scenario is loaded as a whole
or not at all. The new desktop state is built completely before it replaces
the old one, so there is never a moment in which some tools show the new
scenario and others the old one.

| ID | Requirement | Traces to |
|---|---|---|
| FR-31.5 | When a scenario is loaded, the system shall build the complete new simulation state before it replaces the active scenario. | FR-31, NFR-3 |
| FR-31.6 | When a scenario is loaded while another scenario is active, the system shall replace the active scenario completely, so that no element of the previous scenario remains in any desktop view. | FR-31, NFR-3 |
| FR-31.7 | When building the new simulation state fails for any reason, the system shall keep the active scenario as it was. | FR-31, NFR-3, NFR-5 |

**Interacting after loading (FR-32).** Loading is finished only when the
student can work with what was loaded. Every source of scenarios uses the
same path, so a generated scenario behaves exactly like the sample, and
starting a scenario again gives the student a fresh attempt.

| ID | Requirement | Traces to |
|---|---|---|
| FR-32.1 | When a scenario comes from NRP.ai generation (#35), a local fixture or the built-in sample, the system shall validate and load it through the same loading path. | FR-32, AC6, AC7 |
| FR-32.2 | When a scenario is successfully loaded, the system shall show its title and description and refresh every desktop view with its data. | FR-32, AC7 |
| FR-32.3 | When a scenario is successfully loaded, the system shall accept the student's actions on its elements: inspecting, creating and deleting files, terminating processes, closing connections, and running the scripted malware event. | FR-32, AC7 |
| FR-32.4 | When the student starts the active scenario again, the system shall restore its initial data and start a new, empty action history, keeping the previous attempt's history separate. | FR-32, NFR-6 |

### Acceptance criteria

The scenario loader is complete when every criterion below is met. Each one
is copied from story #37 without rewording, followed by a concrete check that
someone who did not write the requirement can perform, and the verification
method. Where a prototype test already covers part of a criterion, it is
named; planned tests are written in CPSC 491. Automated tests run in CI
without a display.

| # | Acceptance criterion (from #37) | How to check it | Verification |
|---|---|---|---|
| AC1 | When a validated scenario is loaded, the system shall initialize the simulated file system using the scenario's file data. | Load a fixture with files in several folders and confirm each file exists at its path with its contents and that its folders can be opened (FR-26.1). | Existing tests: `test_load_generated_json_into_simulation`, `test_load_json_file_and_navigate_from_root` |
| AC2 | When a validated scenario is loaded, the system shall populate the process manager with the scenario's simulated processes. | Load a fixture with two processes and confirm both appear, RUNNING, with their PIDs and names (FR-27.1). | Partly covered by `test_managers_show_scripted_activity_and_containment`; planned: `test_ac2_processes_loaded_running` |
| AC3 | When a validated scenario is loaded, the system shall populate the system log viewer with the scenario's defined events. | Load a fixture with three log entries and confirm all three appear in time order, before "Scenario started." (FR-28.1, FR-28.2). | Planned: `test_ac3_scenario_log_entries_loaded`. Not yet possible: the scenario format has no log entries |
| AC4 | When a validated scenario is loaded, the system shall populate the network activity viewer with the scenario's defined connections. | Load a fixture with connections in different states and confirm each appears with its fields and status, and that the scripted event's connection does not appear until the event runs (FR-29.1, FR-29.2). | Partly covered by `test_managers_show_scripted_activity_and_containment`; planned: `test_ac4_connections_loaded` |
| AC5 | When a validated scenario is loaded, the system shall initialize the incident-response objectives associated with that scenario. | Load a fixture with three objectives and confirm all three exist in order, each not met (FR-30.1). | Planned: `test_ac5_objectives_initialized_not_met`. Not yet possible: the scenario format has no objectives |
| AC6 | When invalid or unvalidated scenario data is provided, the system shall reject the loading request. | Submit malformed JSON, a scenario with a missing field, one with a broken cross-reference and an unreadable file, and confirm each is rejected with a message while an active scenario stays unchanged (FR-31.1 to FR-31.4). | Existing tests: `test_invalid_scenarios_are_rejected`, `test_reject_invalid_simulated_activity`, `test_reject_invalid_json_without_replacing_active_simulation`, `test_invalid_file_and_cancel_keep_active_scenario`, `test_unreadable_file_is_reported` |
| AC7 | When a scenario is successfully loaded, the system shall allow users to interact with its simulated elements. | After loading, delete a file, terminate a process, close a connection and run the scripted event, and confirm each view updates; start the scenario again and confirm its initial data returns with an empty history (FR-32.2 to FR-32.4). | Existing tests: `test_start_inspect_delete_and_restart`, `test_managers_show_scripted_activity_and_containment`, `test_restart_restores_files_and_separate_action_history` |

AC1, AC6 and AC7 are met by the prototype today, and AC2 and AC4 are met in
behavior but need tests of their own. AC3 and AC5 need the scenario format to
gain log entries and objectives (#34) before they can be implemented; until
then, they cannot be checked, and a scripted stand-in does not count as
meeting them.

## Non-functional requirements

| ID | Requirement | Why it matters here |
|---|---|---|
| NFR-1 | AI-generated scenario responses shall be treated as structured data and shall not be executed as Python code, shell commands, malware, or host-system operations. | Prevents untrusted AI output from becoming executable behavior. |
| NFR-2 | Scenario data shall pass Pydantic validation before it is loaded into the simulated environment. | Prevents malformed or unsupported data from corrupting the simulation. |
| NFR-3 | The system shall reject invalid scenario data without partially loading it into the simulated environment. | Keeps the simulation state consistent and predictable. |
| NFR-4 | The system shall not expose API credentials, authentication tokens, or other secrets through the user interface, scenario data, action logs, generated reports, or version control. | Protects external-service credentials and user data. |
| NFR-5 | The system shall fail safe on LLM errors, unavailable services, malformed responses, and validation failures: it shall not crash, shall keep any active scenario unchanged, and shall let the user retry. | Provides a recoverable experience when an external service fails. |
| NFR-6 | Action history shall preserve the chronological order of actions for each scenario attempt. | Accurate ordering is necessary for after-action evaluation. |
| NFR-7 | AI-generated hints and after-action reports shall be based only on the active scenario and recorded user actions provided to the feedback component. | Keeps feedback relevant to the student's actual exercise. |
| NFR-8 | AI-generated hints shall not directly alter scenario state, complete objectives, or perform incident-response actions. | Ensures the student remains responsible for investigating and responding. |
| NFR-9 | The scenario schema, validation rules, and example scenario shall be documented and version-controlled with the project. | Makes generated data reproducible, reviewable, and maintainable. |
| NFR-10 | The system shall produce a clear validation result for every scenario submitted to the validation component. | Makes accepted and rejected scenarios traceable during testing. |

## Acceptance criteria (epic level)

- [ ] A user can configure a scenario by selecting a supported malware type, an
      easy, medium, or hard difficulty level, and an attack path; missing or
      unsupported values prevent generation with a visible message. (#33)
- [ ] A documented scenario schema defines simulated files, processes, logs,
      network activity, and incident-response objectives, with at least one
      valid example. (#34)
- [ ] A valid configuration is sent to the configured LLM service through the
      NRP.ai integration, and an LLM failure shows an error without crashing
      the application. (#35)
- [ ] At least three valid scenarios are accepted and at least three invalid
      scenarios are rejected by the validation tests. (#36)
- [ ] Invalid or unvalidated scenario data cannot be loaded; a validated
      scenario populates the simulated files, processes, logs, network
      activity, and objectives, and the user can interact with them. (#36, #37)
- [ ] Investigation and incident-response actions are listed with timestamps,
      action types, and targets in chronological order, and each scenario
      attempt has its own history. (#38)
- [ ] A completed scenario can produce an after-action report that summarizes
      the incident, evaluates user actions, identifies missed or incorrect
      actions, and gives recommendations. (#39)
- [ ] A user can request an optional hint during an active scenario; hints are
      relevant to the scenario, do not complete objectives or modify the
      environment, and are unavailable when no scenario is active. (#40)
- [ ] Three scenarios from identical parameters are valid and distinguishable,
      three from different parameters are valid and reflect their
      configuration, and the results document parameters, validation results,
      and differences for all six; failed validation is recorded as a failure.
      (#41)
- [ ] AI-generated content is never executed as code, malware, shell commands,
      or direct host-system operations, and no credential appears in the
      repository, UI, logs, or reports. (#35, #36, #37)
- [ ] Every requirement above traces to an objective in proposal §2, and
      `python .github/scripts/check_repo.py` is green.

## Open questions

| Question | Owner | Needed by |
|---|---|---|
| Which malware categories and attack paths does the first configuration interface support? | jvillacorte | Before #33 |
| What exact fields are required for files, processes, logs, network connections, and objectives? | jvillacorte | Before #34 |
| Which NRP.ai API format, model, authentication method, and response mode will be used? **Decided:** the OpenAI-compatible chat-completions API at `https://ellm.nrp-nautilus.io/v1`, a personal Bearer token read from `prototype/.env`, one complete answer per request without streaming, and a model chosen by configuration from the service's model list (see "NRP.ai scenario generation" above). | jvillacorte | Before #35 |
| Should invalid scenario data be regenerated automatically, or rejected with a retry option? **Decided:** regenerated automatically; if a scenario still cannot be produced, the user sees an error and can retry ([architecture.md §6](../design/architecture.md)). | jvillacorte | Before #36 |
| Which user actions are included in the action log and after-action report? | jvillacorte | Before #38, #39 |
| Should hints come from the LLM, predefined guidance, or both? **Decided:** from the LLM, generated live from the current scenario state, only when the user requests one ([architecture.md §6](../design/architecture.md)). | jvillacorte | Before #40 |
| Which scenario fields may vary for identical parameters, and what minimum difference counts as distinct? | jvillacorte | Before #41 |
| What information is excluded from prompts, logs, reports, and external AI requests? | jvillacorte | Before AI integration testing |
