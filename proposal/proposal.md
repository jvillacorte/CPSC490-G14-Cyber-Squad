# Project Proposal — Cyber Sandbox

**Department of Computer Science**
**CPSC 490 Undergraduate Seminar in Computer Science — Proposal for Capstone Project**

**Group 14 — Cyber Squad** · Sponsor: independent
Authors: Goodson, Alex (alexgoodson-1991), Boynton, Daniel (danjobo), Nellesen, Jake (Jake-P-N), Nguyen, Vanna (NguyenVGH), Villacorte, Joseph (jvillacorte)
Repository: https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad
Date: 2026-10-15

## 0. Abstract

Cybersecurity education often emphasizes conceptual knowledge, while opportunities for repeated hands-on practice tend to be more limited in scope and practice. Thus, beginner students can benefit from supplemental environments, where they can safely apply what they have learned by practicing responding to threats without risking damage to a real system.

This project proposes a Rogue-Lite Cybersecurity Training sandbox, an AI-assisted learning environment designed for beginner cybersecurity students. The application would be able to simulate a desktop environment, where users interact and investigate files, processes, logs, and network activity associated with malware incidents. The reach of the threats would remain enclosed within the simulated application, allowing users to practice identifying, containing, removing, and recovering from malicious activities in a controlled setting.

A primary feature of this system is the use of artificial intelligence to create variation between training scenarios. An LLM would be given input parameters, such as difficulty level, malware type, and a path of attack, then generate structured scenario data based on predefined guidelines. Pydantic would be used to validate this data before it is incorporated into the simulation. AI may also provide educational explanations and an after-action report describing the entire attack, and giving feedback on the user’s response.

The end goal of this project is to establish a framework for an accessible and continually repeatable cybersecurity training tool that can supplement traditional coursework with something more closely related to an actual cybersecurity event. Python and PySide6 are tentative options to create the simulated desktop interface, while a local/hosted LLM could be utilized through [NRP.ai](https://nrp.ai), which could support the dynamic scenario generation and feedback.


## 1. Introduction

Cybersecurity courses introduce foundational concepts through lectures, readings, and structured labs. Developing incident-response skills also requires repeated practice interpreting evidence, choosing actions, and evaluating their consequences. Exercises involving real malware require careful isolation and setup, which can create additional barriers for beginners. Repeating a fixed exercise can also reward familiarity with its sequence rather than practice adapting an investigation to new evidence.

This proposal presents Cyber Sandbox, a desktop-style training simulator for beginner cybersecurity students. It represents files, processes, logs, and network connections as simulated evidence inside the application; students can inspect that evidence and practice incident-response actions without running real malware. The intended exercise is to investigate a simulated incident and decide how to identify, contain, remove, and recover from the threat.

The intended audience is beginner cybersecurity students, such as undergraduates who have completed an introductory security course but have not yet handled an incident. These students can name concepts like malware persistence or suspicious network connections but have had little chance to look for them in a working system. The simulator is also meant for instructors who want a repeatable incident exercise that runs on ordinary lab or student computers, without building and maintaining virtual machines or a cyber range. The response actions follow the incident-response activities that NIST describes for detecting, responding to, and recovering from incidents [9].

The longer-term design proposes scenario variation based on selected parameters, with generated scenario data validated before it is loaded into the simulation. A record of student actions could support an after-action report and contextual feedback. The initial prototype is intended to test a small, runnable slice of that design. Whether generated scenarios provide meaningful variation or improve learning remains to be evaluated; those are project goals, not established results.


### 1.1 Related Work

Hands-on cybersecurity training platforms use several formats. TryHackMe offers guided learning paths and labs [1], while Hack The Box Academy organizes training into modules and practical environments [2]. CyberDefenders emphasizes blue-team investigation challenges [3]; LetsDefend offers simulated Security Operations Center (SOC) training [4]; and CyLab Security Academy uses challenge-based learning [5]. These platforms demonstrate complementary ways to teach practical skills; they are not interchangeable products with a single shared scope.

| Existing approach | Documented emphasis | Pros for learners | Cons / tradeoffs for this project | Relation to Cyber Sandbox |
|---|---|---|---|---|
| TryHackMe [1] | Guided learning paths and hands-on labs | Structured guidance supports beginners. | A broad learning path is not as narrowly focused on one desktop incident. | Cyber Sandbox centers on investigating a simulated desktop incident and responding to its artifacts. |
| Hack The Box Academy [2] | Structured training modules and practical cybersecurity environments | Modules cover a range of practical topics. | The broader catalog has a different scope from a focused endpoint simulator. | Cyber Sandbox proposes beginner incident response in one simulated desktop. |
| CyberDefenders [3] | Blue-team investigation and forensic challenges | Investigation challenges offer blue-team practice. | A challenge-centered format differs from the proposed interactive simulated system. | Cyber Sandbox proposes simulated artifacts that change as a student responds. |
| LetsDefend [4] | Simulated SOC training and incident-response workflows | SOC workflows give context for analyst practice. | The SOC focus is broader than this project's endpoint-style exercise. | Cyber Sandbox focuses on desktop evidence and response actions. |
| CyLab Security Academy [5] | Challenge-based cybersecurity learning | Challenges provide opportunities for hands-on practice. | A challenge format differs from the proposed desktop incident workflow. | Cyber Sandbox proposes scenario-based incident investigation and response. |
| Cyber ranges [6] | Realistic networked environments for exercises, with scenario, monitoring, scoring and teaming functions | Realistic systems and complex, team-based scenarios. | Need dedicated infrastructure, staff and preparation [7], which is heavy for a beginner exercise. | Cyber Sandbox simulates one desktop inside a single application instead of running real systems. |
| Lightweight local labs [7] | Virtual-machine labs that run on students' own computers | Scale to large classes without central infrastructure. | Still rely on virtual machines and do not offer every cyber-range function [7]. | Cyber Sandbox needs no virtual machine: its files, processes and connections are application data. |
| CyberCIEGE [8] | A network security simulation packaged as a game, with scenarios written in a scenario definition language | Engaging decision-making about security in a simulated organization. | Focuses on building and managing a secure network rather than investigating one infected endpoint. | Cyber Sandbox focuses on endpoint incident response and proposes generating scenarios from selected parameters. |

Training simulators sit between these platforms and real systems. Cyber ranges recreate networks, services and users so that trainees can practice attack and defense in a controlled environment; a systematic review of 100 publications classifies their functions into scenario, monitoring, scoring, management and teaming capabilities [6]. Their realism has a cost: they require sophisticated infrastructure, considerable resources, and staff to prepare and maintain, which is a poor fit for simple exercises run for many students [7]. Lightweight labs that run virtual machines on students' own computers reduce that cost but do not provide every cyber-range function [7]. (One such tool is named Cyber Sandbox Creator; it is unrelated to this project.) Simulation games take a different route: CyberCIEGE models a network and its users in a game world, and educators write its scenarios in a scenario definition language [8].

Cyber Sandbox's proposed distinction is its combination of a desktop-like simulated system, beginner-focused incident-response actions, and parameterized scenario generation. The prototype is planned to keep simulated state in memory rather than use a full cyber-range deployment or virtual-machine image, and to separate that state from host files, processes, and network settings. Generated content would be treated as untrusted input and validated before loading, while recorded actions could inform feedback. This is a focused complement to existing paths, labs, investigation platforms, SOC simulations, and challenges—not a claim that those platforms lack safety, scenario variety, or feedback. The safety boundary, quality of generated scenarios, and educational value of repeated variation still require implementation and evaluation. [[task:#113]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/113)


### 1.2 Problem Statements

P1-  Limited Acceess to Safe, Practical Cybersecurity Training: Beginning cybersecurity students need the opportunity to apply their foundational knowledge to practical security events, but providing hands-on malware exercuses can present challenges with safety and environment configuration depending on the level of experience the student has. Working with real malware requires carefully isolated environments and additional security precautions in order to prevent unintended effects on the host system.

P2- Limited Scenario Variation and ability for Repeated Learning Opportunities: Predetermined cybersecurity training scenarios may become less effective upon repetition, as students can become familiar witht he overall structure, expected events, and where to find the answers without actually training any practical experience. This can limit opportunities for students to practice adapting their skills to unfamiliar threats and situations when the time requires.

| Problem | Addressed by |
|---|---|
| P1 Limited access to safe and practical cybersecurity training | Goal 1: Develop an interactive and secure cybersecurity training environment (#22) |
| P2 Limited scenario variation and opportunities for repeated learning experiences | Goal 2: Integrate AI-assisted mechanics through scenario generation and custom-generated feedback (#23) |

## 2. Goals and Objectives

- **Goal 1: Develop an interactive and secure cybersecurity training environment** (Epic [[epic:#22]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/22))
  - Objective 1.1: Create a simulated desktop interface that contains a file explorer, process manager, system log viewer, and network activity viewer. ([[story:#24]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/24))
  - Objective 1.2: Implement a virtual file system that allows users to inspect, create, and delete simulated files. ([[story:#25]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/25))
  - Objective 1.3: Create a process manager for the desktop environment that allows users to inspect and terminate running simulated programs and processes. ([[story:#26]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/26))
  - Objective 1.4: Develop a system log viewer that displays timestamped events associated with the simulated system, including malware activity. ([[story:#27]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/27))
  - Objective 1.5: Develop a network activity viewer that displays simulated connections, including source and destination addresses, ports, and connection status. ([[story:#28]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/28))
  - Objective 1.6: Implement at least two simulated malware behaviors that modify simulated files, processes, and network activity while restricting their effects to the internal application. ([[story:#29]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/29))
  - Objective 1.7: Verify through separate test cases that each simulated malware behavior does not modify host-system files, processes, or network configurations. ([[story:#30]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/30))
  - Objective 1.8: Implement incident-response controls that allow users to identify, contain, remove, and recover from simulated malware threats. ([[story:#31]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/31))
  - Objective 1.9: Implement scenario controls that allow users to start, complete, restart, and reset training scenarios. ([[story:#32]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/32))

- **Goal 2: Integrate AI-assisted mechanics through scenario generation and custom-generated feedback** (Epic [[epic:#23]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/23))
  - Objective 2.1: Develop a scenario configuration interface that allows users to select malware type, difficulty level (easy, medium, or hard), and attack path. ([[story:#33]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/33))
  - Objective 2.2: Define a structured scenario schema containing simulated files, processes, logs, network activity, and incident-response objectives. ([[story:#34]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/34))
  - Objective 2.3: Integrate an LLM through [NRP.ai](https://nrp.ai) to generate structured cybersecurity scenarios based on user-selected parameters. ([[story:#35]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/35))
  - Objective 2.4: Implement Pydantic validation that accepts scenarios meeting predefined requirements and rejects scenarios containing invalid or unsupported data. ([[story:#36]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/36))
  - Objective 2.5: Implement a scenario loader that converts validated AI-generated data into interactive elements within the simulated desktop environment. ([[story:#37]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/37))
  - Objective 2.6: Develop an action-logging system that records user investigation and incident-response actions in chronological order. ([[story:#38]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/38))
  - Objective 2.7: Generate an AI-assisted after-action report that summarizes the simulated attack information, evaluates user actions, and recommends alternative incident-response procedures. ([[story:#39]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/39))
  - Objective 2.8: Implement an optional AI-assisted hint system that provides contextual information during an active training scenario. ([[story:#40]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/40))
  - Objective 2.9: Generate at least three distinct and structurally valid scenarios using identical input parameters to demonstrate scenario variability, and test three additional scenarios using different input parameters. ([[story:#41]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/41))



## 3. Proposed Approaches

Our project proposes an **in-memory cybersecurity simulation** to train beginner incident-response skills.

Instead of manipulating host operating-system resources, the application is intended to model files, processes, system logs, and network activity inside application state. This design aims to make training repeatable and prevent accidental harm to the user's machine while allowing realistic investigation and response workflows; the isolation behavior still requires implementation and testing.

For scenario generation, we will combine **user-selected parameters** (malware type, difficulty, attack path) with an LLM integration to produce structured scenario data. Because LLM output can be inconsistent, generated scenarios are treated strictly as data and must pass schema validation before they can be loaded into the training environment. This design reduces unsafe or malformed outputs while preserving scenario variability.

We selected this approach over static handcrafted scenarios because it supports repeated practice with varied incidents and stronger learning transfer. We also selected this approach over host-level sandbox execution because Sprint 2 priorities are specification, design clarity, and a reliable prototype skeleton, not high-risk runtime behavior. Detailed implementation choices, environment/tooling, and diagram artifacts are documented in §4.

## 4. Required Environment, Resources, and Planned Activities

### Environment and resources

The planned implementation uses Python 3.x, PySide6 for the desktop interface, and Pydantic for scenario validation. Python supports rapid development of the in-memory simulation and its AI integration; PySide6 provides a desktop-style interface, while Pydantic can reject malformed scenario data before it is loaded. Development and demonstrations are intended to run locally on Python-supported Windows, macOS, and Linux machines, avoiding production deployment complexity while enabling repeatable clean-clone runs. These are design choices, not claims that the prototype already runs on all three platforms. [[task:#59]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/59) [[task:#93]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/93)

The prototype keeps its simulated files in memory and restarts the sample from a predefined fixture. Its file operations do not intentionally modify host files; isolation for future malware behaviors still needs separate tests. The project is independent, requires no sponsor dataset, and plans to use local machines rather than production hosting for the prototype. These choices reduce external dependencies while the team validates the simulation design. [[task:#60]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/60)

For AI-assisted generation and feedback, the team plans to use an NRP.ai-compatible LLM endpoint with an account and API key supplied through environment variables. The checked-in `.env.example` contains no secrets. While NRP.ai access is pending, an optional command-line spike requests fictional scenario data from a local Ollama server and validates it using the current minimal schema. A trainee can save the output and select it in the prototype, which validates it again before loading; this does not establish that the NRP.ai integration works. [[task:#79]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/79) [[sub-task:#126]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/126) [[feature:#129]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/129) [[task:#130]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/130)

GitHub Issues and Projects, pull requests, GitHub Actions, `check_repo.py`, and the sprint-report workflow support traceability and review of the work described in §3. The prototype uses `pytest` for its limited scenario schema, simulated file actions, and interface; CI fails if tests are not collected. Tests of the complete scenario schema and isolation of each future malware behavior remain to be implemented. [[task:#83]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/83) [[task:#60]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/60)

### Prototype implementation details

**Presentation (`ui/`).** The PySide6 window offers a start screen for the sample or a selected JSON file and a file view for navigating virtual directories, inspecting and creating text files, and confirming deletion. Errors are displayed without replacing the active simulation. The process, log, and network views are not implemented. Setup and run commands are in [prototype/README.md](../prototype/README.md). [[task:#60]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/60) [[task:#130]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/130)

**Simulation (`sim/`).** The controller validates scenario data before replacing the active engine; the engine holds virtual files and derived directories in memory and records file actions. Starting the sample or loading a file again creates fresh state. Simulated file paths are not used as host file paths; malware behavior, directory creation, and the other simulated desktop components remain future work. [[task:#60]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/60) [[task:#130]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/130)

**Scenario (`scenario/`).** The loader reads a user-selected host JSON file and validates it using the minimal Pydantic model: a title, description, and nonempty collection of simulated text files with unique paths. The sample follows the same validation path. This is not the full planned schema; AI generation is not integrated into the GUI, although a separate local Ollama experiment exists. [[task:#130]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/130) [[sub-task:#126]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/126)

### Requirements and design narrative

**Requirements.** The two specifications turn the §2 objectives into testable requirements. The training-environment specification gives 23 functional requirements for Goal 1: the four desktop views; file, process, log and network behavior; two simulated malware behaviors, a Trojan and ransomware; a separate host-isolation test for each; incident-response actions; and the scenario lifecycle. Its network activity viewer section breaks FR-11 to FR-13 into 16 more detailed requirements. Its four non-functional requirements keep all simulation state in memory, represent malware only as changes to that state, forbid touching host files, processes or network settings, and require restart and reset to restore the initial state without host access. The AI-scenarios specification gives 57 functional requirements for Goal 2: configuration, the scenario schema, generation through NRP.ai, Pydantic validation, loading, action logging, after-action reports, hints and variability testing. Its ten non-functional requirements treat AI output as data that is never executed, require validation before loading and all-or-nothing loading, keep credentials out of the interface, scenario data, logs, reports and version control, and require the application to fail safe when the LLM service fails. [[task:#46]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/46) [[task:#47]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/47)

**Acceptance criteria.** The specifications end with 15 epic-level acceptance criteria for Goal 1 and 11 for Goal 2. For example, a student can switch between the four desktop views without restarting; invalid actions are rejected without changing the simulation state; separate tests show that the Trojan and the ransomware each leave host files, processes and network configuration unchanged; at least three valid scenarios are accepted and at least three invalid ones rejected; a hint never completes an objective or changes the environment; and three scenarios generated from identical parameters are valid and distinguishable. Both specifications also require every requirement to trace to a §2 objective and the repository check to pass.

**Components.** The architecture (Figure 1) has three layers. The presentation layer, built with PySide6, holds the scenario configuration screen, the simulated desktop with its four views and its incident-response and scenario controls, and the hint panel and after-action report view; it displays information and forwards input but holds no logic. The simulation core holds an application controller that runs the scenario lifecycle; an incident-response controller that is the single entry point for user actions and rejects invalid ones; a simulation engine, the only component allowed to change simulation state; the in-memory simulated system state; the action log; and an objective evaluator. The AI integration layer holds the scenario generator; an NRP.ai API adapter, the only component with network access; the Pydantic validator; the scenario loader; the hint and after-action report generator; and local scenario fixtures that can be played when NRP.ai is unavailable. [[task:#53]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/53) [[task:#70]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/70)

**Data model.** The data model (Figure 4) separates what a scenario is from what happens while it is played. A scenario configuration produces one scenario payload, which contains file artifacts, process records, network connections, system log entries and incident-response objectives. A simulation session loads one payload and owns its chronological action log entries, its hint requests and at most one after-action report. A session is one run of a scenario; because the application controller opens a new attempt each time a scenario starts or restarts, every attempt keeps its own action history. [[task:#56]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/56)

**Key decisions and rejected alternatives.** Section 3 records the choice of an in-memory simulation over host-level sandbox execution, and of generated over static, handcrafted scenarios. The architecture adds six decisions, each made over the alternatives named here. An application controller coordinates the components, rather than the interface calling each one directly, so that the logic can be tested without opening a window. Built-in Trojan and ransomware behaviors run during play, rather than behavior defined by the AI, so the AI produces only starting data. Hints are generated live by the LLM only when the student asks, rather than pre-generated tiered hints stored in the scenario or hints that appear automatically. A scenario that fails validation is regenerated automatically, rather than showing the student the errors or returning them to configuration. Nothing is saved to disk, rather than writing action logs and reports to files. A scenario ends when all objectives are met or when the student chooses to finish, rather than only one of those.

**Open questions and what is not designed yet.** Of the 18 open questions in the two specifications, four have been decided. The 14 still open include the specific Trojan and ransomware effects and when the Trojan activates ([[story:#29]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/29)); which actions count as identifying, containing, removing and recovering ([[story:#31]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/31)); what evidence will show that host files, processes and network settings were not modified ([[story:#30]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/30)); which malware categories and attack paths the configuration screen offers first ([[story:#33]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/33)); the exact fields of the full scenario schema ([[story:#34]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/34)); the NRP.ai API format, model and authentication method ([[story:#35]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/35)); which scenario fields may vary for identical parameters ([[story:#41]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/41)); and what information is left out of prompts, logs and reports. The architecture also leaves undesigned the retry limits and timeouts for generation, how LLM calls run without freezing the PySide6 window, and how the application responds if the simulation reaches an invalid state. The network activity viewer and the virtual file system are the components designed in the most detail so far. [[task:#112]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/112)

### Diagrams

Figure references in this section correspond to design artifacts in `docs/design/`.

- **Figure 1. High-level architecture diagram** — [docs/design/architecture.md](../docs/design/architecture.md)

  Figure 1 shows the three planned layers of the application: a PySide6 presentation layer, an in-memory simulation core, and an AI integration layer. It also marks two intended safety boundaries: simulated operations stay within in-memory state rather than modifying host resources, and NRP.ai output must pass Pydantic validation before the scenario loader can place it in the simulation [[task:#53]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/53).

  ![Figure 1: High-level architecture diagram](../docs/design/images/architecture-diagram.png)
  *Figure 1: High-level architecture showing the presentation layer, the AI integration layer with its untrusted-data boundary, and the in-memory simulation core with its host-isolation boundary.*

- **Figure 2. System context diagram** — [docs/design/system-context.md](../docs/design/system-context.md)

  Figure 2 defines the application boundary: the student interacts with the local Cyber Sandbox, which may exchange requests and generated content with an external NRP.ai-compatible service. The host operating system is outside the boundary and must not be accessed or changed by simulated activity; scenario state and action history are in memory, not in an external database. This context view complements Figure 1's internal component layers, Figure 3's data flow, Figure 4's scenario and action-log entities, and Figure 5's interaction sequence [[task:#54]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/54).

  ![Figure 2: System context diagram showing the student, the local Cyber Sandbox application, the optional NRP.ai-compatible service, and the host-isolation constraint.](../docs/design/System-context-diagram.png)
  *Figure 2: System context and external boundaries. The application exchanges scenario data with the student and optional LLM service; simulated activity remains separate from host operating-system resources.*

- **Figure 3. Data flow diagram** — [docs/design/data-flow.md](../docs/design/data-flow.md)

  Figure 3 illustrates the end-to-end data lifecycle, detailing external inputs, internal transformations across NRP.ai and Pydantic validation boundaries, and in-memory action logging and reporting.

  ![Figure 3: System Data Flow Diagram](../docs/design/images/data-flow-diagram.png)
  *Figure 3: System Data Flow Diagram modeling parameter input through generation, validation, desktop loading, chronological action logging, and after-action reporting.*

- **Figure 4. ER diagram for scenario schema and action logs** — [docs/design/data-model.md](../docs/design/data-model.md)

  Figure 4 opens up the data held inside the Cyber Sandbox box of the system context diagram (Figure 2). A scenario configuration (malware type, difficulty and attack path) initiates one scenario payload, which defines the simulated files, processes, network connections, system log entries and incident-response objectives the student investigates. A simulation session loads that payload and records the student's actions in order, the hints they request, and the after-action report that evaluates the session [[task:#56]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/56) [[task:#111]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/111).

  ![Figure 4: ER diagram for scenario schema and action logs](../docs/design/images/data-model-diagram.png)
  *Figure 4: Entity-relationship diagram linking the scenario configuration and payload (files, processes, network connections, log entries and objectives) to the simulation session, its action log, hint requests and after-action report.*

- **Figure 5. Sequence diagram for critical scenario flow** — [docs/design/scenario-sequence.md](../docs/design/scenario-sequence.md)

  Figure 5 traces one scenario over time across the boundary that Figure 2 draws between the user and the Cyber Sandbox. The user's configuration goes to the application controller, which has the scenario generator create a scenario; the Pydantic validator checks it and the scenario loader hands it back before the simulation engine builds the simulated desktop. The user then works the challenge on the desktop, the incident-response controller checks each action, and the after-action report generator returns the results to the user [[task:#57]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/57).

  ![Figure 5: Sequence diagram for critical scenario flow](../docs/design/images/sequence.png)
  *Figure 5: Sequence from scenario configuration through generation, validation and loading to the simulated desktop challenge, incident-response checks and the after-action report.*

- **Figure 6. User flow / screen-flow diagram** — [docs/design/user-flow.md](../docs/design/user-flow.md)

  Figure 6 shows the trainee's path from scenario setup through investigation and incident-response actions to scenario completion and the after-action report.

  ![Figure 6: User Flow / Screen-Flow Diagram](../docs/design/images/user-flow-diagram.png)
  *Figure 6: User flow diagram covering scenario start, investigation actions, response actions, and completion/report flow.*

- **Figure 7. Virtual file system component flow** — [docs/design/virtual-file-system.md](../docs/design/virtual-file-system.md)

  Figure 7 shows how a student's file action travels from the file explorer through the incident-response controller to the simulation engine, the only component that edits the in-memory file tree. Malware and incident-response actions use the same path, a change signal redraws the explorer, and nothing reaches host files [[task:#99]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/99).

  ![Figure 7: Virtual file system component flow](../docs/design/images/vfs-components.png)
  *Figure 7: Virtual file system component flow showing the explorer, the incident-response controller, the in-memory simulation core and the forbidden path to host files.*

- **Figure 8. Create and delete file operations** — [docs/design/virtual-file-system.md](../docs/design/virtual-file-system.md)

  Figure 8 shows the checks for creating and deleting a simulated file, the shared rejection path that leaves state unchanged, and the logging and redraw step that follows every successful change [[task:#99]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/99).

  ![Figure 8: Create and delete file operations](../docs/design/images/vfs-operations.png)
  *Figure 8: Create and delete operations with their validation checks, rejection path, and logging and redraw step.*

- **Figure 9. Network activity viewer components** — [docs/design/network-activity-viewer.md](../docs/design/network-activity-viewer.md)

  Figure 9 shows how the network activity viewer fits into the architecture. The viewer sits in the presentation layer and holds no data of its own: it learns about connections through change notifications from the in-memory network state, and it sends the student's close requests to the incident-response controller, which rejects invalid requests and passes valid ones to the simulation engine. The engine is the only component that writes to the network state, whether the change comes from the scenario loader, a malware network event, or a containment action, and the network state has no link to the host computer's network. [[task:#106]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/106)

  ![Figure 9: Network activity viewer components](../docs/design/images/network-viewer-components.png)
  *Figure 9: Network activity viewer components, showing the single writer of network state, change notifications to the viewer, and the forbidden link to the host network.*

- **Figure 10. Connection-status lifecycle** — [docs/design/network-activity-viewer.md](../docs/design/network-activity-viewer.md)

  Figure 10 shows the four states of a simulated connection and every transition between them. Listeners start as LISTENING and outbound connections as ESTABLISHED; the normal path continues through TIME_WAIT to CLOSED, mirroring what a real operating system reports, while a containment action moves any open connection straight to CLOSED. CLOSED is final, so closed connections remain visible as a record of what the student contained until a scenario reset discards them. [[task:#107]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/107)

  ![Figure 10: Connection-status lifecycle](../docs/design/images/network-connection-states.png)
  *Figure 10: Connection-status state diagram with the event that triggers each transition.*

- **Figure 11. Network viewer wireframe** — [docs/design/network-activity-viewer.md](../docs/design/network-activity-viewer.md)

  Figure 11 shows the viewer as a tab of the simulated desktop during a Trojan scenario. A five-column connection list fills most of the window, a newly created connection is highlighted and a closed one is greyed, and a details panel beside the list shows the selected connection's protocol, connection ID, direction and owning process, with a link to that process in the process manager and a button that closes the connection as a containment action. [[task:#108]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/108)

  ![Figure 11: Network viewer wireframe](../docs/design/images/network-viewer-wireframe.png)
  *Figure 11: Network viewer wireframe with numbered notes tying each part of the screen to the acceptance criteria of Objective 1.5.*

### Specification and design documents

| Document | Kind | Covers | Issues |
|---|---|---|---|
| [docs/specs/training-environment.md](../docs/specs/training-environment.md) | specification | Goal 1 requirements for the interactive, secure training environment | [[task:#46]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/46), [[feature:#101]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/101) |
| [docs/specs/ai-scenarios.md](../docs/specs/ai-scenarios.md) | specification | Goal 2 requirements for AI-assisted scenario generation and feedback | [[task:#47]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/47) |
| [docs/specs/desktop-interface.md](../docs/specs/desktop-interface.md) | specification | Desktop interface requirements and current PySide6 prototype status for Objective 1.1 | [[story:#24]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/24) |
| [docs/design/architecture.md](../docs/design/architecture.md) | design | High-level architecture and component boundaries | [[task:#53]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/53), [[task:#70]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/70) |
| [docs/design/system-context.md](../docs/design/system-context.md) | design | System boundary and external actors/services | [[task:#54]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/54) |
| [docs/design/data-flow.md](../docs/design/data-flow.md) | design | Data flow from user input through AI generation, validation, loading, and reporting | [[task:#55]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/55) |
| [docs/design/network-activity-viewer.md](../docs/design/network-activity-viewer.md) | design | Components, connection lifecycle, screen layout and key decisions for the network activity viewer (Objective 1.5) | [[feature:#105]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/105), [[task:#106]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/106), [[task:#107]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/107), [[task:#108]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/108), [[task:#109]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/109), [[task:#110]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/110) |
| [docs/design/data-model.md](../docs/design/data-model.md) | design | ER/data model for scenario schema and action logs | [[task:#56]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/56) |
| [docs/design/scenario-sequence.md](../docs/design/scenario-sequence.md) | design | Sequence flow across configure/generate/validate/load/play/report | [[task:#57]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/57) |
| [docs/design/user-flow.md](../docs/design/user-flow.md) | design | User flow/game-loop and screen transitions | [[task:#58]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/58) |
| [docs/design/virtual-file-system.md](../docs/design/virtual-file-system.md) | design | Capabilities, component flow and file operations for the in-memory virtual file system | [[task:#99]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/99) |

#### Document summaries

`docs/specs/training-environment.md` defines the Goal 1 requirements for the simulated desktop training environment, including functional behavior for file/process/log/network views, malware simulation, incident-response controls, and scenario lifecycle actions. It explicitly defines in-scope and out-of-scope behavior and formalizes host isolation as a core safety constraint. The specification also provides acceptance criteria and open questions to guide implementation and testing work linked to Goal 1 stories.

The specification also contains a dedicated section for the network activity viewer (Objective 1.5), which turns the general requirements FR-11 to FR-13 into a specification that can be implemented directly in CPSC 491. It defines what a simulated connection contains: the five columns shown in the connection list, the protocol, connection ID, direction and owning process shown when a connection is selected, the three supported protocols, and the four connection states, including the CLOSED state that containment actions produce. It then breaks FR-11, FR-12 and FR-13 into sixteen detailed requirements covering how connections are displayed, how the display updates when connections are created or change state, how connections generated by simulated malware reach the viewer through a single network event from the malware behavior engine, and what the viewer must never do to the host computer's network. Finally, it restates each of the story's six acceptance criteria with a concrete check and the automated test or manual verification planned for implementation. [[feature:#101]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/101) [[task:#102]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/102) [[task:#103]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/103) [[task:#104]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/104)

`docs/specs/ai-scenarios.md` defines the Goal 2 requirements for scenario configuration, AI generation, validation, loading, action logging, after-action reporting, hinting, and variability testing. It treats AI output as structured data and requires validation before loading to preserve reliability and safety. The document provides objective-traceable functional and non-functional requirements with acceptance criteria aligned to Goal 2 stories.

`docs/specs/desktop-interface.md` describes the intended desktop views and distinguishes them from the current PySide6 file-view prototype. Process, log and network views and switching between them are still planned. [[story:#24]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/24)

`docs/design/architecture.md` documents the high-level component structure of the system and the trust boundaries between UI, simulation core, AI integration, validation, and reporting paths. It explains how components communicate and where responsibilities are separated to preserve host isolation. This serves as the primary structural reference for prototype folder layout and implementation planning.

`docs/design/system-context.md` shows what is inside the Cyber Sandbox system boundary and what remains external, including users and external AI services. It clarifies interface points and dependency edges that affect reliability, security, and operational assumptions. This context diagram anchors environmental/resource decisions and reduces ambiguity about integration scope.

`docs/design/data-flow.md` describes how scenario data moves from user-selected parameters through AI generation, validation, loading into simulation state, and onward into logs/reports. It identifies transformations, checkpoints, and failure points where invalid data must be rejected safely. This flow supports test planning and traceability for Goal 2 behaviors.

`docs/design/data-model.md` captures the conceptual entities and relationships needed for scenario definitions and action-history records used in evaluation/reporting. It defines core data structures that should remain consistent across generation, validation, simulation, and analysis steps. The model supports consistency in both implementation and test-case design.

**Architecture decisions and open design.** The planned controller mediates between the UI and core instead of having the UI call every component directly; simulated state stays in memory rather than saving action logs and reports to disk. The architecture chooses built-in simulated malware behavior over AI-defined behavior at runtime, and live, on-request AI hints over pre-generated hints. Retry limits, API contracts, malware effects, and responsive handling of AI calls are not designed yet. These are planned decisions, not claims that those components exist in the prototype. [[task:#53]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/53) [[task:#72]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/72)

**Data model decisions and open design.** The conceptual model separates scenario artifacts from runtime sessions and chronological action records; generated payloads are to pass Pydantic validation rather than be loaded as unchecked data. It models live hint requests instead of the earlier alternative of storing pre-generated tiered hints. Exact fields and constraints for the full files, processes, logs, connections, and objectives schema remain open; the implemented file-only model is smaller. [[task:#56]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/56) [[task:#70]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/70)

**Data flow decisions and open design.** The planned flow moves selected parameters through generation, validation and loading before presenting simulated state, with action history supporting reports. The architecture chooses automatic regeneration after invalid AI output instead of immediately returning validation errors or configuration; retry limits and timeouts remain unspecified. The current JSON-loading slice instead displays validation errors and does not regenerate, and the NRP.ai integration and reporting flow remain unimplemented. [[task:#55]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/55) [[task:#72]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/72)

`docs/design/network-activity-viewer.md` designs the network activity viewer specified for Objective 1.5, so that it can be implemented directly in CPSC 491. It places the viewer in the presentation layer of the architecture and defines its components and their interfaces: a Pydantic connection model, an in-memory network state that notifies subscribers of every change, the simulation engine as the only writer of that state, and a single network event through which simulated malware creates or changes connections. It then traces a connection's lifecycle through its four states, lays out the screen as a tab of the simulated desktop with a connection list and a details panel, records seven key decisions together with the alternatives that were rejected, the most important being to simulate connections rather than read the host computer's network, and lists what is deliberately left for later, including implementation, integration with the malware behavior engine, filtering, and packet-level detail. [[feature:#105]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/105) [[task:#106]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/106) [[task:#107]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/107) [[task:#108]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/108) [[task:#109]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/109) [[task:#110]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/110)

`docs/design/scenario-sequence.md` details the temporal interaction sequence among system components during the critical scenario lifecycle. It clarifies when each subsystem is called, what responses are expected, and where validation/failure handling occurs. This sequence reference reduces integration ambiguity and informs interface contract decisions.

`docs/design/user-flow.md` describes the end-user flow through configuration, scenario execution, investigation/response actions, and completion/reporting. It maps major screens/states and transitions to ensure usability and alignment with learning objectives. This document helps ensure that UI behavior remains consistent with both Goal 1 functionality and Goal 2 AI-assisted workflows.

`docs/design/virtual-file-system.md` defines the capabilities of the simulated file system for Objective 1.2: loading, navigating, inspecting, creating and deleting files, all held in memory. It lists the fields each simulated file carries, the methods other components call, and the inputs that are rejected without changing state. Figures 7 and 8 show how file actions pass through the simulation core and how create and delete reject bad input. It also describes how host isolation is tested and which files make up the deliverable, so the objective can be implemented and verified without open questions.

### Planned activities — the work items

This subsection walks through the tasks that carry out the goals and objectives in §2. The epics and user stories themselves are linked in §2; only task-type work items are cited here. The paragraphs are grouped by purpose and, within each group, by sprint, and each one names the owner, the sprint, and the goal the task serves.

**Requirements and specifications.** In Sprint 2, jvillacorte turned each goal into a written requirements list. Creating the requirements list for Goal 1 ([[task:#46]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/46)) serves Goal 1, the interactive and secure training environment, and produced `docs/specs/training-environment.md`. Creating the requirements list for Goal 2 ([[task:#47]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/47)) serves Goal 2, the AI-assisted scenario mechanics, and produced `docs/specs/ai-scenarios.md`.

**Design diagrams.** Sprint 2 produced most of the design figures in this section. danjobo drew the high-level architecture diagram ([[task:#53]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/53)), Figure 1, which serves both Goal 1 and Goal 2 by fixing the layers and safety boundaries shared by the whole system. alexgoodson-1991 drew the data flow diagram for scenario generation and evaluation ([[task:#55]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/55)), Figure 3, which serves Goal 2. NguyenVGH drew the ER diagram for the scenario schema and action logs ([[task:#56]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/56)), Figure 4, which also serves Goal 2. Jake-P-N drew the UML sequence diagram for the critical scenario flow ([[task:#57]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/57)), Figure 5, which serves Goals 1 and 2 because the flow crosses both the desktop and the AI pipeline. jvillacorte drew the user flow diagram for the game loop and desktop screens ([[task:#58]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/58)), Figure 6, which serves Goal 1. In Sprint 3, NguyenVGH completed the system context diagram for Cyber Sandbox ([[task:#54]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/54)), Figure 2, which serves Goals 1 and 2 by drawing the boundary between the application and its users and external AI service. alexgoodson-1991 completed the virtual file system design doc ([[task:#99]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/99)), which defines the design behind Figures 7 and 8 for Objective 1.2.

**Network activity viewer.** For Objective 1.5, the team specified the network activity viewer ([[feature:#101]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/101)) by defining connection fields, protocols, states, and details ([[task:#102]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/102)), expanding the functional requirements ([[task:#103]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/103)), and making its acceptance criteria testable ([[task:#104]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/104)). The team is now designing the viewer ([[feature:#105]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/105)) by documenting component responsibilities ([[task:#106]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/106)), connection-state transitions ([[task:#107]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/107)), the screen wireframe ([[task:#108]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/108)), design decisions and rejected alternatives ([[task:#109]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/109)), and what remains undesigned ([[task:#110]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/110)).

**Proposal writing.** In Sprint 2, jvillacorte wrote §3, proposed approaches ([[task:#61]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/61)), and NguyenVGH wrote the §4 environment and resources ([[task:#59]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/59)); both serve Goals 1 and 2 by explaining how the whole system will be built. In Sprint 3 the writing turns to finishing the proposal. The team has tasks for the spring implementation timeline in §6 ([[task:#80]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/80)), the project development plan ([[task:#84]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/84)), the outcomes and AI disclosure in §§5 and 7 ([[task:#82]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/82)), report draft #1 ([[task:#81]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/81)), a sourced comparison in §§1 and 1.1 ([[task:#113]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/113)), and the requirements and design narrative for §4 ([[task:#112]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/112)). The §4 environment-and-resources prose task ([[task:#93]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/93)) and planned-activities prose task ([[task:#94]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/94)) are complete; the reference-completion task is also complete ([[task:#83]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/83)).

**Word export.** The team updated the course converter and proposal paragraph formatting so the Word submission uses the template and groups issue references in its appendix ([[task:#97]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/97)). Regenerate the Word file after the latest proposal edits, visually review it, and replace the remaining proposal placeholders before submission.

**Prototype.** Jake-P-N's prototype skeleton task supports the offline sample and smoke run described above ([[task:#60]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/60)). A separate local Ollama spike explores generation and validation, while the NRP.ai integration and live verification remain outstanding ([[task:#79]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/79)). The initial tests cover this slice only; separate tasks cover the complete scenario-validation behavior ([[task:#114]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/114)) and host isolation for simulated malware behaviors ([[task:#115]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/115)).

**Sprint 4 desktop work.** NguyenVGH owns the desktop shell feature ([[feature:#136]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/136)), navigation task ([[task:#137]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/137)), and navigation check ([[sub-task:#138]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/138)). Jake-P-N owns process management ([[feature:#139]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/139), [[task:#141]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/141), [[sub-task:#142]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/142)) and the log viewer ([[feature:#143]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/143), [[task:#144]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/144), [[sub-task:#145]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/145)). These support Goal 1.

**Sprint 4 simulation work.** For Goal 1, danjobo owns isolated malware behavior ([[feature:#146]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/146), [[task:#147]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/147), [[sub-task:#148]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/148)) and scenario controls ([[feature:#152]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/152), [[task:#153]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/153), [[sub-task:#154]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/154)); alexgoodson-1991 owns response controls ([[feature:#149]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/149), [[task:#150]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/150), [[sub-task:#151]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/151)).

**Sprint 4 scenario work.** For Goal 2, NguyenVGH owns scenario configuration ([[feature:#155]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/155), [[task:#156]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/156), [[sub-task:#157]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/157)); jvillacorte owns the full schema ([[feature:#158]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/158), [[task:#159]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/159), [[sub-task:#160]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/160)); and danjobo owns the NRP.ai adapter ([[feature:#161]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/161), [[task:#162]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/162), [[sub-task:#163]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/163)).

**Sprint 4 evaluation work.** For Goal 2, jvillacorte owns action logging ([[feature:#164]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/164), [[task:#165]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/165), [[sub-task:#166]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/166)), reporting ([[feature:#167]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/167), [[task:#168]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/168), [[sub-task:#169]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/169)), and variability evaluation ([[feature:#173]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/173), [[task:#174]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/174), [[sub-task:#175]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/175)); alexgoodson-1991 owns optional hints ([[feature:#170]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/170), [[task:#171]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/171), [[sub-task:#172]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/172)). jvillacorte also owns the cross-goal documentation reconciliation ([[task:#140]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/140)).

**Process and alignment.** In Sprint 2, the team reviewed diagram tasks and priorities ([[task:#44]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/44)), set the project vision and task distribution ([[task:#45]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/45)), and backfilled story metadata and typed references ([[task:#62]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/62)). In Sprint 3, danjobo aligned the data model and data flow with the architecture and marked spec questions addressed by those decisions ([[task:#70]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/70), [[task:#72]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/72), [[task:#73]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/73)); the sprint review records remain open ([[task:#85]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/85)). The develop-to-main consolidation was merged and its tracking task is closed, though the prototype and diagram work still have outstanding gaps ([[task:#88]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/88)). The Sprint 3 release of the prototype, design documents and sprint review records from develop to main is tracked as its own task ([[task:#134]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/134)).

**Team infrastructure.** The team updated the repository README and set up a Discord server for communication ([[task:#13]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/13), [[task:#86]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/86)). Earlier workflow issues for CODEOWNERS and synchronizing the integration branch are closed as not planned ([[task:#4]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/4), [[task:#6]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/6)).

**Meetings and instructor feedback.** The team's [initial Sprint 3 meeting](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/91) and [second Sprint 3 meeting](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/92) recorded planning questions and actions. Instructor feedback addressed [goals and objectives](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/21), [Word export](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/19), [standalone writing tasks](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/17), [sprint end dates](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/15), and [writing-task points](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/10). These meeting and feedback records are not currently typed as feature or task issues.

## 5. Project Outcomes

> Describe the outcomes or deliverables, e.g., final project report, user
> manuals, source code, data or database files, etc.
>
> Note: the deliverables always include the team GitHub repository, which
> must already contain prototype v0 (a thin end-to-end proof-of-concept,
> however small, running when this proposal is submitted). Briefly describe
> what your v0 demonstrates and how to run it.

〈**One or two paragraphs** explaining the project outcome overall — what will
exist when the project is finished, and what it will let someone do. Keep it
prose, not a checklist; name the deliverables inside the paragraphs, and say
briefly what prototype v0 demonstrates today and how to run it.〉

## 6. Project Timeline

This is the implementation plan for CPSC 491 in spring, not this semester's proposal sprints. The objectives from §2 are built in five phases, ordered so that each phase builds on the one before it. Phase 1, Foundation, builds the foundation every other component depends on: the scenario schema, validation, loader, desktop shell, scenario controls and action log. Phase 2, Evidence views and live generation, adds the remaining evidence views and moves the riskiest dependency, live generation through NRP.ai, as early as the schema allows. Phase 3, Malware and response, adds malware behaviors with an isolation test for each, plus the response controls that act on them. Phase 4, AI feedback and variability, adds the AI feedback features that need a complete scenario and action log. Phase 5, the final week, is reserved for integration and the final demo.

| Task (objective) | Milestone | Owner | Est. hours | Spring phase |
|-----------|----------------|--------|------|--------|
| 2.2 Scenario schema ([[story:#34]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/34)) | Full schema covers files, processes, logs, network activity and objectives | jvillacorte | 12 | 1 (weeks 1–4) |
| 2.4 Pydantic validation ([[story:#36]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/36)) | Valid scenarios load; invalid ones are rejected with a reason | jvillacorte | 20 | 1 (weeks 1–4) |
| 2.5 Scenario loader ([[story:#37]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/37)) | A validated scenario populates every simulated component | danjobo | 20 | 1 (weeks 1–4) |
| 1.1 Simulated desktop ([[story:#24]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/24)) | Desktop shell opens each component window | NguyenVGH | 20 | 1 (weeks 1–4) |
| 1.2 Virtual file system ([[story:#25]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/25)) | File explorer reads the full schema and reflects later malware changes | alexgoodson-1991 | 20 | 1 (weeks 1–4) |
| 1.9 Scenario controls ([[story:#32]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/32)) | Start, complete, restart and reset work end to end | NguyenVGH | 12 | 1 (weeks 1–4) |
| 2.6 Action logging ([[story:#38]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/38)) | Every investigation and response action is recorded in order | NguyenVGH | 12 | 1 (weeks 1–4) |
| 1.3 Process manager ([[story:#26]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/26)) | Inspect and terminate simulated processes | Jake-P-N | 12 | 2 (weeks 5–8) |
| 1.4 System log viewer ([[story:#27]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/27)) | Timestamped events, including malware activity, are listed | Jake-P-N | 8 | 2 (weeks 5–8) |
| 1.5 Network activity viewer ([[story:#28]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/28)) | Connections show addresses, ports and status | danjobo | 12 | 2 (weeks 5–8) |
| 2.1 Scenario configuration ([[story:#33]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/33)) | Trainee selects malware type, difficulty and attack path | NguyenVGH | 12 | 2 (weeks 5–8) |
| 2.3 NRP.ai LLM integration ([[story:#35]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/35)) | Live NRP.ai generation produces a scenario that passes validation | danjobo | 20 | 2 (weeks 5–8) |
| 1.6 Simulated malware behaviors ([[story:#29]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/29)) | Two behaviors change simulated files, processes and network activity | danjobo | 20 | 3 (weeks 9–11) |
| 1.7 Host-isolation tests ([[story:#30]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/30)) | A separate test per behavior shows no host change | alexgoodson-1991 | 20 | 3 (weeks 9–11) |
| 1.8 Incident-response controls ([[story:#31]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/31)) | Identify, contain, remove and recover work on simulated threats | alexgoodson-1991 | 20 | 3 (weeks 9–11) |
| 2.7 After-action report ([[story:#39]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/39)) | Report summarizes the attack, evaluates actions and suggests alternatives | NguyenVGH | 20 | 4 (weeks 12–14) |
| 2.8 Optional hints ([[story:#40]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/40)) | Hints appear only on request and use scenario context | alexgoodson-1991 | 20 | 4 (weeks 12–14) |
| 2.9 Scenario variability ([[story:#41]](https://github.com/jvillacorte/CPSC490-G14-Cyber-Squad/issues/41)) | Three scenarios from identical inputs and three from different inputs validate | jvillacorte | 20 | 4 (weeks 12–14) |
| Integration, final demo and report | Stable build, verified README and final submission | Whole team | 40 | 5 (week 15) |

Totals: Phase 1 116 hours, Phase 2 64, Phase 3 60, Phase 4 60, and 40 for wrap-up, about 340 hours in all. By owner, before the shared wrap-up: alexgoodson-1991 80, NguyenVGH 76, danjobo 72, jvillacorte 52, Jake-P-N 20.

The timeline rests on these assumptions:

- **Schedule.** A 15-week spring semester. Calendar dates will be set once the CPSC 491 schedule is published; the phases give the order and relative length.
- **Estimates.** Hours are estimated from each story's points at about 4 hours per point, including tests and review. The team will replace these with its measured velocity after the first spring sprint.
- **Owners.** Owners are the current story assignees on the project board. The team is rebalancing workload, so owners may change; the order of work does not depend on who owns it.
- **Sponsor and data.** The project is independent and needs no sponsor time or sponsor dataset. All scenario data is generated or written by the team and is fictional.
- **AI service.** NRP.ai access, an account and an API key are available by Phase 2. If they are not, the team continues with the local Ollama spike so Phase 3 is not blocked, and live NRP.ai integration moves later.
- **Hardware.** Development runs on team members' own laptops with Python and PySide6; no special hardware or production hosting is needed.

## 7. AI Usage

> Per the course AI policy (see the syllabus, Use of AI Tools), disclose the
> AI tools used in preparing this proposal and the prototype: which tools,
> for what tasks (e.g., code generation, test writing, debugging,
> diagramming), and approximately what fraction of each artifact was
> AI-assisted.
>
> Reminder: the prose of this proposal must be your own writing. You remain
> fully responsible for the correctness of all AI-assisted work, including
> the prototype code.

〈Your disclosure. Naming the tool is not disclosure — name what it drafted,
what fraction of each artifact was AI-assisted, and how you verified it.〉


## 8. References

[1] TryHackMe, "Beginner Path," https://tryhackme.com/beginner-path

[2] Hack The Box, "Academy," https://academy.hackthebox.com/

[3] CyberDefenders, "Blue Team CTF Challenges," https://cyberdefenders.org/blueteam-ctf-challenges/

[4] LetsDefend, "SOC Analyst Learning Path," https://app.letsdefend.io/path/soc-analyst-learning-path

[5] CyLab Security Academy, "CyLab Security Academy," https://cylabacademy.org/

[6] M. M. Yamin, B. Katt, and V. Gkioulos, "Cyber ranges and security testbeds: Scenarios, functions, tools and architecture," *Computers & Security*, vol. 88, art. 101636, 2020. https://doi.org/10.1016/j.cose.2019.101636

[7] J. Vykopal, P. Čeleda, P. Seda, V. Švábenský, and D. Tovarnák, "Scalable learning environments for teaching cybersecurity hands-on," in *Proc. IEEE Frontiers in Education Conference (FIE)*, 2021. https://arxiv.org/abs/2110.10004

[8] C. E. Irvine, M. F. Thompson, and K. Allen, "CyberCIEGE: Gaming for information assurance," *IEEE Security & Privacy*, vol. 3, no. 3, May–Jun. 2005.

[9] A. Nelson, S. Rekhi, M. Souppaya, and K. Scarfone, "Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile," NIST SP 800-61r3, Apr. 2025. https://doi.org/10.6028/NIST.SP.800-61r3
