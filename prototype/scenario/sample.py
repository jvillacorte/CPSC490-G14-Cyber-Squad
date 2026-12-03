SAMPLE_SCENARIO = {
    "title": "Suspicious download",
    "description": (
        "Investigate the simulated downloads and remove the suspicious file. "
        "All files are fictional and exist only in this application."
    ),
    "files": [
        {
            "path": "/home/student/Downloads/readme.txt",
            "contents": "A normal note about the student's course materials.",
        },
        {
            "path": "/home/student/Downloads/unexpected-update.txt",
            "contents": "An unexpected update appeared after a suspicious email.",
        },
    ],
    "processes": [
        {"pid": 101, "name": "desktop", "description": "Simulated desktop session.", "suspicious": False},
        {"pid": 202, "name": "browser", "description": "Simulated web browser.", "suspicious": False},
    ],
    "connections": [
        {
            "id": "browser-1", "source_ip": "192.0.2.10", "source_port": 51000,
            "destination_ip": "198.51.100.20", "destination_port": 443,
            "protocol": "TCP", "status": "ESTABLISHED", "pid": 202,
            "description": "Simulated browser connection.",
        },
    ],
    "malware_event": {
        "description": "A suspicious update started a process and opened an outbound connection.",
        "process": {
            "pid": 313, "name": "unexpected-update", "suspicious": True,
            "description": "A simulated process launched from the suspicious download.",
        },
        "connection": {
            "id": "update-1", "source_ip": "192.0.2.10", "source_port": 52000,
            "destination_ip": "203.0.113.42", "destination_port": 4444,
            "protocol": "TCP", "status": "ESTABLISHED", "pid": 313,
            "description": "Simulated suspicious outbound connection.",
        },
    },
}
