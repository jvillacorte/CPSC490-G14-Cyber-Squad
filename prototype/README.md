# Cyber Sandbox prototype

This offline proof of concept opens a PySide6 start menu and validates either
the predefined scenario or a selected JSON scenario with Pydantic. Start the
scenario, select a simulated file
to inspect its contents and file information (name, path, size, SHA-256 and
created and modified times), navigate into virtual directories, create a simulated
text file, and confirm deletion to remove it from the in-memory state. Return
to the start screen and start the sample again or reload a JSON file to restore
that scenario. Simulated paths are data; these actions do not operate on host
files.

The **Processes**, **Network**, and **System log** tabs show the same
in-memory scenario. Select entries for details; terminate a running process
or close a connection with confirmation. Closed connections remain visible.
To demonstrate new activity, select **Run scripted malware event** in the
sample: it adds a suspicious process, connection, and timestamped log entry.
The button runs once per scenario and is disabled for scenarios without an
event. File and containment actions also appear in the log. Restarting a
scenario resets the simulation. No host processes or network connections are
inspected or modified.

## Setup and run

From a clean clone, using Python 3.10–3.13:

```bash
cd prototype
python -m venv ../../cyber-sandbox-venv
```

On Debian/Ubuntu, install the Qt runtime libraries before installing Python
dependencies:

```bash
sudo apt-get install libegl1 libgl1
```

The environment lives outside the repository so repository checks do not scan
it. Activate it with `source ../../cyber-sandbox-venv/bin/activate` on
macOS/Linux or `..\..\cyber-sandbox-venv\Scripts\activate` in Windows Command
Prompt (`..\..\cyber-sandbox-venv\Scripts\Activate.ps1` in PowerShell), then run:

```bash
python -m pip install -r requirements.txt
python start_simulation.py
```

The application needs a graphical desktop. It does not need an API key or
network connection. `.env.example` records that no configuration is needed yet.
PySide6 is constrained to the 6.8 series, which supports these Python versions.

## Tests

With the same environment active:

```bash
python -m pip install pytest
python -m pytest -q
```

The UI tests use Qt's offscreen platform, so they also run without a display.

## Optional local AI spike

This separate command-line experiment uses a local [Ollama](https://ollama.com/)
server. Install Ollama, start its local server, and download a model, for
example `ollama pull llama3.2`. Model downloads require internet access and
local storage; performance depends on your hardware. With the prototype's
Python environment active, run:

```bash
python generate_scenario.py --model llama3.2
```

To use the result in the GUI, save it to a new file outside the repository
and then select **Load scenario JSON** on the start screen:

```bash
python -X utf8 generate_scenario.py --model llama3.2 > ../../generated-scenario.json
python start_simulation.py
```

The redirection overwrites that file. If generation fails, it may leave an
empty file; check for errors before loading. The file is read from the host
only when selected; simulated file operations remain in memory. The app
validates the file again, reports errors without replacing the active
simulation, and opens `/home/student` when present or `/` otherwise.

The command sends a fictional-scenario prompt and a Pydantic JSON schema to
`http://127.0.0.1:11434/api/chat`. Generated scenarios must include files,
initial processes, an open initial connection, and a scripted event with a
suspicious process and an open connection. Process IDs, connection IDs, and
connection ownership must satisfy the sandbox's validation rules. The event
and containment actions create system log entries in the sandbox; the JSON
does not provide log entries. Older file-only scenarios can still be loaded
in the GUI, but the generator rejects incomplete output. If the event
connection's PID is missing, null, or differs from its process PID, the
generator sets it to the event process PID. It also assigns unique IDs to
duplicate connections, the event process, and unreferenced initial processes.
The scripted event process is marked suspicious if the model omits the flag
or sets it to false.
If duplicate initial process IDs are referenced by a connection, ownership is
ambiguous and the generator asks the model to correct them instead. Corrections
are reported on standard error and the entire result is still validated. If
validation fails,
the generator asks Ollama to correct its response, for up to three attempts.
Progress and final validation errors are reported on standard error. The
command prints validated JSON, or exits nonzero if the server is
unavailable, the response is malformed, or validation fails.
Each request can take up to 180 seconds. No API key is needed for the
default local server. Generated content is untrusted data, never executed.

The spike uses the prototype schema with additional generator requirements,
not the full scenario schema or an AI-backed GUI. Its tests use simulated
responses and do not need Ollama. On Windows, a team member ran the command
with Ollama 0.40.16 and `llama3.2` before the manager requirements were added;
it returned a scenario accepted by the earlier schema. This single run does
not establish output quality, consistency, or performance. The output
included a `.pdf` path with text contents, though
binary-file handling is not implemented. This local experiment does not
complete the NRP.ai endpoint requirement in #79.

## Current limits

The prototype schema is not the full scenario schema, and the GUI does not
implement AI generation, a general malware behavior engine, deleting or
creating directories, objective evaluation, or reports. The scripted event
does not execute malware, run automatically, or simulate packets. Terminating
a process does not automatically close its connections; close them separately.
Logs and action history are held in memory only. Timestamps use the computer's
clock. File timestamps are set when a scenario loads or a file
is created; scenarios cannot set their own times yet, and files cannot be edited,
so the modified time always equals the created time. The isolation checks
cover the implemented file, process, and network operations, not future
malware behaviors.

The [sample scenario](scenario/sample.py) illustrates the supported structure:
nonempty `title` and `description` strings, a nonempty `files` array, and
optional `processes`, `connections`, and a one-shot `malware_event`. Each
file has a unique, absolute normalized virtual `path` and a string `contents`.
Unexpected fields, invalid paths, and file/directory path conflicts are
rejected before the state is replaced. Process IDs and connection IDs must be
unique, connection addresses and ports must be valid, and owning PIDs must
refer to the corresponding simulated process. Older file-only scenarios remain
supported; they start with empty process and network lists.
