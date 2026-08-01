#!/usr/bin/env python3
"""Inspect a machine before running Hugging Face Speech-to-Speech."""

from __future__ import annotations

import argparse
import ctypes.util
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


MIN_PYTHON = (3, 10)
COMMANDS = ("git", "uv", "docker", "nvidia-smi", "llama-server", "speech-to-speech")
SECRET_NAMES = ("OPENAI_API_KEY", "HF_TOKEN", "OPENROUTER_API_KEY")
PYTHON_MODULES = ("torch", "sounddevice", "speech_to_speech")


def command_details(command: str) -> dict[str, Any]:
    path = shutil.which(command)
    result: dict[str, Any] = {"available": bool(path), "path": path}
    if not path or command in {"llama-server", "speech-to-speech"}:
        return result

    version_args = {
        "git": ("--version",),
        "uv": ("--version",),
        "docker": ("--version",),
        "nvidia-smi": ("--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"),
    }
    try:
        completed = subprocess.run(
            (command, *version_args[command]),
            check=False,
            capture_output=True,
            text=True,
            timeout=8,
        )
        lines = (completed.stdout or completed.stderr).strip().splitlines()
        result["version"] = lines[0] if lines else None
        result["version_exit_code"] = completed.returncode
    except (OSError, subprocess.TimeoutExpired) as exc:
        result["version_error"] = str(exc)
    return result


def inspect_repo(repo: Path | None) -> dict[str, Any] | None:
    if repo is None:
        return None

    resolved = repo.expanduser().resolve()
    result: dict[str, Any] = {
        "path": str(resolved),
        "exists": resolved.exists(),
        "looks_like_project": False,
    }
    pyproject = resolved / "pyproject.toml"
    if not pyproject.is_file():
        return result

    text = pyproject.read_text(encoding="utf-8", errors="replace")
    result["looks_like_project"] = 'name = "speech-to-speech"' in text
    result["has_readme"] = (resolved / "README.md").is_file()
    result["has_agents"] = (resolved / "AGENTS.md").is_file()
    result["has_uv_lock"] = (resolved / "uv.lock").is_file()

    if (resolved / ".git").exists() and shutil.which("git"):
        for key, args in (
            ("commit", ("rev-parse", "--short", "HEAD")),
            ("branch", ("branch", "--show-current")),
        ):
            completed = subprocess.run(
                ("git", "-C", str(resolved), *args),
                check=False,
                capture_output=True,
                text=True,
                timeout=5,
            )
            if completed.returncode == 0:
                result[key] = completed.stdout.strip()
        status = subprocess.run(
            ("git", "-C", str(resolved), "status", "--short"),
            check=False,
            capture_output=True,
            text=True,
            timeout=5,
        )
        if status.returncode == 0:
            result["dirty"] = bool(status.stdout.strip())
    return result


def recommendations(system: str, machine: str, commands: dict[str, Any]) -> list[str]:
    notes: list[str] = []
    if system == "Darwin" and machine.lower() in {"arm64", "aarch64"}:
        notes.append("Start with: speech-to-speech --local_mac_optimal_settings")
        notes.append("Prefer MLX-backed components before CPU-only fallbacks.")
    elif system == "Linux" and commands["nvidia-smi"]["available"]:
        notes.append("Verify CUDA runtime and VRAM before selecting model sizes.")
        notes.append("Read the current upstream Qwen3-TTS CUDA wheel note.")
    else:
        notes.append("Start with a hosted or separately served LLM backend.")
        notes.append("Benchmark local STT and TTS before running the full pipeline.")
    if not commands["uv"]["available"]:
        notes.append("uv is absent; install it or use an isolated venv.")
    return notes


def collect(repo: Path | None) -> dict[str, Any]:
    system = platform.system()
    machine = platform.machine()
    commands = {name: command_details(name) for name in COMMANDS}
    return {
        "python": {
            "executable": sys.executable,
            "version": platform.python_version(),
            "supported": sys.version_info >= MIN_PYTHON,
        },
        "platform": {
            "system": system,
            "release": platform.release(),
            "machine": machine,
            "processor": platform.processor(),
        },
        "commands": commands,
        "python_modules": {
            name: importlib.util.find_spec(name) is not None for name in PYTHON_MODULES
        },
        "native_audio_libraries": {
            "portaudio": ctypes.util.find_library("portaudio"),
            "sndfile": ctypes.util.find_library("sndfile"),
        },
        "credentials_present": {
            name: bool(os.environ.get(name)) for name in SECRET_NAMES
        },
        "repo": inspect_repo(repo),
        "recommendations": recommendations(system, machine, commands),
    }


def print_human(report: dict[str, Any]) -> None:
    py = report["python"]
    os_info = report["platform"]
    print(f"Python: {py['version']} ({py['executable']}) supported={py['supported']}")
    print(f"Platform: {os_info['system']} {os_info['release']} {os_info['machine']}")

    print("\nCommands:")
    for name, details in report["commands"].items():
        suffix = f" - {details.get('version')}" if details.get("version") else ""
        print(f"  {name}: {'yes' if details['available'] else 'no'}{suffix}")

    print("\nPython modules:")
    for name, available in report["python_modules"].items():
        print(f"  {name}: {'yes' if available else 'no'}")

    print("\nNative audio libraries:")
    for name, value in report["native_audio_libraries"].items():
        print(f"  {name}: {value or 'not found'}")

    print("\nCredential variables (values are never shown):")
    for name, present in report["credentials_present"].items():
        print(f"  {name}: {'set' if present else 'not set'}")

    if report["repo"] is not None:
        print("\nRepository:")
        for key, value in report["repo"].items():
            print(f"  {key}: {value}")

    print("\nRecommendations:")
    for note in report["recommendations"]:
        print(f"  - {note}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, help="Path to a speech-to-speech checkout")
    parser.add_argument("--json", action="store_true", help="Emit JSON")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Fail for unsupported Python or an invalid supplied checkout",
    )
    args = parser.parse_args()

    report = collect(args.repo)
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print_human(report)

    if args.strict:
        invalid_repo = report["repo"] is not None and not report["repo"]["looks_like_project"]
        if not report["python"]["supported"] or invalid_repo:
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
