from ipaddress import ip_address
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class SimulatedFile(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    path: str
    contents: str

    @field_validator("path")
    @classmethod
    def valid_virtual_path(cls, path: str) -> str:
        parts = path.split("/")
        if (
            not path.startswith("/")
            or "\\" in path
            or "\x00" in path
            or any(part in ("", ".", "..") for part in parts[1:])
        ):
            raise ValueError("A file path must be an absolute, normalized virtual path")
        return path


class SimulatedProcess(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    pid: int = Field(gt=0)
    name: str = Field(min_length=1)
    description: str = Field(min_length=1)
    suspicious: bool = False


class SimulatedConnection(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    id: str = Field(min_length=1)
    source_ip: str
    source_port: int = Field(ge=0, le=65535)
    destination_ip: str
    destination_port: int = Field(ge=0, le=65535)
    protocol: Literal["TCP", "UDP"]
    status: Literal["LISTENING", "ESTABLISHED", "TIME_WAIT", "CLOSED"]
    pid: int | None = Field(default=None, gt=0)
    description: str = Field(min_length=1)

    @field_validator("source_ip", "destination_ip")
    @classmethod
    def valid_ip(cls, value: str) -> str:
        ip_address(value)
        return value


class MalwareEvent(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    description: str = Field(min_length=1)
    process: SimulatedProcess
    connection: SimulatedConnection


class Scenario(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    files: tuple[SimulatedFile, ...] = Field(min_length=1, strict=False)
    processes: tuple[SimulatedProcess, ...] = Field(default=(), strict=False)
    connections: tuple[SimulatedConnection, ...] = Field(default=(), strict=False)
    malware_event: MalwareEvent | None = None

    @model_validator(mode="after")
    def unique_paths(self) -> "Scenario":
        paths = [file.path for file in self.files]
        if len(paths) != len(set(paths)):
            raise ValueError("Simulated file paths must be unique")
        file_paths = set(paths)
        for path in paths:
            parts = path.split("/")
            if any("/".join(parts[:index]) in file_paths for index in range(2, len(parts))):
                raise ValueError("A simulated file cannot also be a directory")
        pids = [process.pid for process in self.processes]
        ids = [connection.id for connection in self.connections]
        if self.malware_event:
            pids.append(self.malware_event.process.pid)
            ids.append(self.malware_event.connection.id)
            if self.malware_event.connection.pid != self.malware_event.process.pid:
                raise ValueError("Malware connection must belong to its process")
        if len(pids) != len(set(pids)):
            raise ValueError("Process IDs must be unique; duplicate IDs make ownership ambiguous")
        if len(ids) != len(set(ids)):
            raise ValueError("Connection IDs must be unique")
        initial_pids = {process.pid for process in self.processes}
        if any(c.pid is not None and c.pid not in initial_pids for c in self.connections):
            raise ValueError("Initial connections must reference an initial process")
        return self
