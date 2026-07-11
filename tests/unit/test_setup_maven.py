from __future__ import annotations

import subprocess
from pathlib import Path


def test_parse_java_major_handles_maven_java_8_and_21():
    from tools.setup.maven import parse_java_major

    assert parse_java_major("Java version: 1.8.0_472, vendor: Azul Systems") == 8
    assert parse_java_major('openjdk version "21.0.5" 2024-10-15') == 21


def test_run_maven_rejects_java_below_21(monkeypatch, tmp_path, capsys):
    from tools.setup import maven

    calls: list[list[str]] = []

    def fake_run(command, **kwargs):
        calls.append(command)
        return subprocess.CompletedProcess(
            command,
            0,
            stdout="Apache Maven\nJava version: 1.8.0_472, vendor: Azul Systems\n",
            stderr="",
        )

    monkeypatch.setattr(maven, "find_maven_command", lambda: Path("mvn"))
    monkeypatch.setattr(maven.subprocess, "run", fake_run)

    assert maven.run_maven(tmp_path, ["clean", "package"]) == 1
    assert calls == [["mvn", "-version"]]
    assert "Java 21+ is required" in capsys.readouterr().err


def test_run_maven_runs_when_maven_uses_java_21(monkeypatch, tmp_path):
    from tools.setup import maven

    calls: list[list[str]] = []

    def fake_run(command, **kwargs):
        calls.append(command)
        if command == ["mvn", "-version"]:
            return subprocess.CompletedProcess(
                command,
                0,
                stdout='Apache Maven\nJava version: 21.0.5, vendor: Eclipse Adoptium\n',
                stderr="",
            )
        return subprocess.CompletedProcess(command, 7)

    monkeypatch.setattr(maven, "find_maven_command", lambda: Path("mvn"))
    monkeypatch.setattr(maven.subprocess, "run", fake_run)

    assert maven.run_maven(tmp_path, ["clean", "package"]) == 7
    assert calls == [["mvn", "-version"], ["mvn", "clean", "package"]]
