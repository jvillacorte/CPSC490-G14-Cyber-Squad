import io
import json
import threading
from copy import deepcopy
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.error import HTTPError, URLError

import pytest

import generate_scenario
from scenario.loader import load_scenario_file
from scenario.sample import SAMPLE_SCENARIO
from sim.controller import SimulationController


def response_with_content(content):
    return io.BytesIO(json.dumps({"message": {"content": content}}).encode())


def test_generation_requests_schema_and_returns_validated_json(monkeypatch, capsys):
    def fake_urlopen(request, timeout):
        payload = json.loads(request.data)
        assert request.full_url == generate_scenario.OLLAMA_URL
        assert timeout == generate_scenario.TIMEOUT_SECONDS
        assert payload["model"] == "example-model"
        assert payload["format"] == generate_scenario.GeneratedScenario.model_json_schema()
        assert payload["stream"] is False
        return response_with_content(json.dumps(SAMPLE_SCENARIO))

    monkeypatch.setattr(generate_scenario, "urlopen", fake_urlopen)

    assert generate_scenario.main(["--model", "example-model"]) == 0
    output = capsys.readouterr()
    assert json.loads(output.out) == SAMPLE_SCENARIO
    assert output.err == ""


def test_local_http_request_validates_response(monkeypatch, capsys):
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers["Content-Length"])
            self.server.payload = json.loads(self.rfile.read(length))
            body = json.dumps({"message": {"content": json.dumps(SAMPLE_SCENARIO)}}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        monkeypatch.setattr(
            generate_scenario, "OLLAMA_URL", f"http://127.0.0.1:{server.server_port}/api/chat"
        )
        assert generate_scenario.main(["--model", "example-model"]) == 0
        assert server.payload["format"] == generate_scenario.GeneratedScenario.model_json_schema()
        assert json.loads(capsys.readouterr().out) == SAMPLE_SCENARIO
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


@pytest.mark.parametrize("pid", [999, None, "missing"])
def test_event_connection_pid_is_aligned_and_validated(monkeypatch, capsys, pid):
    invalid = deepcopy(SAMPLE_SCENARIO)
    connection = invalid["malware_event"]["connection"]
    if pid == "missing":
        del connection["pid"]
    else:
        connection["pid"] = pid
    requests = []

    def fake_urlopen(request, timeout):
        requests.append(json.loads(request.data))
        return response_with_content(json.dumps(invalid))

    monkeypatch.setattr(generate_scenario, "urlopen", fake_urlopen)
    assert generate_scenario.main(["--model", "example-model"]) == 0
    output = capsys.readouterr()
    assert json.loads(output.out) == SAMPLE_SCENARIO
    assert "Aligned the scripted event connection" in output.err
    assert len(requests) == 1


def test_invalid_scenario_is_sent_back_for_correction(monkeypatch, capsys):
    invalid = deepcopy(SAMPLE_SCENARIO)
    invalid["malware_event"]["connection"]["id"] = "browser-1"
    requests = []

    def fake_urlopen(request, timeout):
        requests.append(json.loads(request.data))
        data = invalid if len(requests) == 1 else SAMPLE_SCENARIO
        return response_with_content(json.dumps(data))

    monkeypatch.setattr(generate_scenario, "urlopen", fake_urlopen)
    assert generate_scenario.main(["--model", "example-model"]) == 0
    output = capsys.readouterr()
    assert json.loads(output.out) == SAMPLE_SCENARIO
    assert "attempt 2/3" in output.err
    assert len(requests) == 2
    messages = requests[1]["messages"]
    assert json.loads(messages[-2]["content"]) == invalid
    assert "Process IDs and connection IDs must be unique" in messages[-1]["content"]


def test_repeated_invalid_responses_are_rejected_after_limit(monkeypatch, capsys):
    invalid = deepcopy(SAMPLE_SCENARIO)
    invalid["malware_event"]["connection"]["pid"] = 999
    invalid["malware_event"]["connection"]["id"] = "browser-1"
    requests = []

    def fake_urlopen(request, timeout):
        requests.append(json.loads(request.data))
        return response_with_content(json.dumps(invalid))

    monkeypatch.setattr(generate_scenario, "urlopen", fake_urlopen)
    assert generate_scenario.main(["--model", "example-model"]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert "Process IDs and connection IDs must be unique" in output.err
    assert len(requests) == generate_scenario.MAX_ATTEMPTS


def test_generated_json_loads_and_supports_managers(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(
        generate_scenario, "urlopen",
        lambda *args, **kwargs: response_with_content(json.dumps(SAMPLE_SCENARIO)),
    )
    assert generate_scenario.main(["--model", "example-model"]) == 0
    path = tmp_path / "scenario.json"
    path.write_text(capsys.readouterr().out, encoding="utf-8")
    scenario = load_scenario_file(str(path))
    controller = SimulationController()
    controller.start_scenario(scenario.model_dump())
    assert controller.processes() and controller.connections()

    controller.run_malware_event()
    event = scenario.malware_event
    assert event is not None
    controller.terminate_process(event.process.pid)
    controller.close_connection(event.connection.id)
    assert controller.processes()[-1].status == "TERMINATED"
    assert controller.connections()[-1].status == "CLOSED"
    assert [entry.event_type for entry in controller.events()][-3:] == [
        "MALWARE", "PROCESS_TERMINATE", "CONNECTION_CLOSE"
    ]


@pytest.mark.parametrize(
    ("modify", "message"),
    [
        (lambda data: data.pop("processes"), "processes"),
        (lambda data: data.update(processes=[]), "processes"),
        (lambda data: data.pop("connections"), "connections"),
        (lambda data: data.pop("malware_event"), "malware_event"),
        (lambda data: data["connections"][0].update(status="CLOSED"),
         "initial connection must be open"),
        (lambda data: data["malware_event"]["process"].update(suspicious=False),
         "event process must be suspicious"),
        (lambda data: data["malware_event"]["connection"].update(status="CLOSED"),
         "event connection must be open"),
        (lambda data: data["malware_event"]["connection"].update(pid="999"),
         "Input should be a valid integer"),
        (lambda data: data["malware_event"]["connection"].update(id="browser-1"),
         "Process IDs and connection IDs must be unique"),
        (lambda data: data["connections"][0].update(pid=999),
         "Initial connections must reference an initial process"),
    ],
)
def test_incomplete_or_inconsistent_manager_data_is_rejected(monkeypatch, capsys, modify, message):
    data = deepcopy(SAMPLE_SCENARIO)
    modify(data)
    monkeypatch.setattr(
        generate_scenario, "urlopen",
        lambda *args, **kwargs: response_with_content(json.dumps(data)),
    )
    assert generate_scenario.main(["--model", "example-model"]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert message in output.err


@pytest.mark.parametrize(
    "response",
    [
        b"not JSON",
        b'{"message": {}}',
        json.dumps({"message": {"content": "not JSON"}}).encode(),
        json.dumps({"message": {"content": '{"title": "Incomplete"}'}}).encode(),
    ],
)
def test_invalid_responses_are_rejected(monkeypatch, capsys, response):
    monkeypatch.setattr(generate_scenario, "urlopen", lambda *args, **kwargs: io.BytesIO(response))

    assert generate_scenario.main(["--model", "example-model"]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert "rejected" in output.err


@pytest.mark.parametrize(
    "error",
    [
        URLError("unavailable"),
        TimeoutError(),
        HTTPError(generate_scenario.OLLAMA_URL, 404, "not found", {}, None),
    ],
)
def test_service_errors_are_reported(monkeypatch, capsys, error):
    def fail(*args, **kwargs):
        raise error

    monkeypatch.setattr(generate_scenario, "urlopen", fail)

    assert generate_scenario.main(["--model", "missing-model"]) == 1
    output = capsys.readouterr()
    assert not output.out
    assert "failed" in output.err
