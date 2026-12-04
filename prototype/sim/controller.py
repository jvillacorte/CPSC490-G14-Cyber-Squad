from scenario.models import Scenario
from sim.engine import DirectoryEntry, FileDetails, ProcessState, SimulationEngine, SystemEvent
from scenario.models import SimulatedConnection


class SimulationController:
    def __init__(self):
        self.scenario: Scenario | None = None
        self.engine: SimulationEngine | None = None

    def start_scenario(self, data: object) -> Scenario:
        scenario = Scenario.model_validate(data)
        engine = SimulationEngine(scenario)
        self.scenario = scenario
        self.engine = engine
        return scenario

    def file_paths(self) -> tuple[str, ...]:
        return self._active_engine().paths

    def list_directory(self, path: str) -> tuple[DirectoryEntry, ...]:
        return self._active_engine().list_directory(path)

    def create_file(self, directory: str, name: str, contents: str = "") -> str:
        return self._active_engine().create_file(directory, name, contents)

    def inspect_file(self, path: str) -> FileDetails:
        return self._active_engine().inspect_file(path)

    def delete_file(self, path: str) -> None:
        self._active_engine().delete_file(path)

    def processes(self) -> tuple[ProcessState, ...]:
        return self._active_engine().processes

    def connections(self) -> tuple[SimulatedConnection, ...]:
        return self._active_engine().connections

    def events(self) -> tuple[SystemEvent, ...]:
        return self._active_engine().events

    def terminate_process(self, pid: int) -> None:
        self._active_engine().terminate_process(pid)

    def close_connection(self, connection_id: str) -> None:
        self._active_engine().close_connection(connection_id)

    def run_malware_event(self) -> None:
        self._active_engine().run_malware_event()

    def _active_engine(self) -> SimulationEngine:
        if self.engine is None:
            raise RuntimeError("Start a scenario before using the simulation")
        return self.engine
