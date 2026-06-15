#!/usr/bin/env python3
"""Generate TTS audio with the Boson Higgs Audio API."""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import shlex
import sys
import urllib.error
import urllib.request
from pathlib import Path


API_URL = "https://api.boson.ai/v1/audio/speech"
MODEL = "higgs-audio-v3-tts"


def load_env(path: Path) -> None:
    if not path.exists():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        try:
            value = shlex.split(value)[0] if value else ""
        except ValueError:
            value = value.strip("\"'")
        if key and key not in os.environ:
            os.environ[key] = value


def data_uri_for_file(path: Path) -> str:
    mime, _ = mimetypes.guess_type(path.name)
    if not mime:
        suffix = path.suffix.lower()
        if suffix == ".wav":
            mime = "audio/wav"
        elif suffix == ".mp3":
            mime = "audio/mpeg"
        elif suffix == ".flac":
            mime = "audio/flac"
        elif suffix == ".opus":
            mime = "audio/opus"
        else:
            mime = "application/octet-stream"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def read_input(args: argparse.Namespace) -> str:
    if args.input_file:
        return Path(args.input_file).read_text(encoding="utf-8").strip()
    if args.input:
        return args.input.strip()
    raise SystemExit("Provide --input or --input-file.")


def build_payload(args: argparse.Namespace) -> dict:
    payload = {
        "model": args.model,
        "input": read_input(args),
        "response_format": args.format,
    }
    if args.voice:
        payload["voice"] = args.voice
    if args.ref_audio:
        ref = args.ref_audio
        ref_path = Path(ref)
        payload["ref_audio"] = data_uri_for_file(ref_path) if ref_path.exists() else ref
    if args.ref_text:
        payload["ref_text"] = args.ref_text
    return payload


def post_audio(api_key: str, payload: dict, output: Path, api_url: str) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        api_url,
        data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            output.write_bytes(response.read())
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"Boson API HTTP {exc.code}: {body[:1000]}") from exc
    except urllib.error.URLError as exc:
        raise SystemExit(f"Boson API request failed: {exc}") from exc


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate audio with Boson Higgs Audio TTS.")
    parser.add_argument("--input", help="Text to synthesize.")
    parser.add_argument("--input-file", help="UTF-8 file containing text to synthesize.")
    parser.add_argument("--output", required=True, help="Output audio path.")
    parser.add_argument("--voice", default=None, help="Preset voice name or custom voice ID.")
    parser.add_argument("--ref-audio", default=None, help="Reference audio path, URL, data URI, or base64.")
    parser.add_argument("--ref-text", default=None, help="Transcript for the reference audio.")
    parser.add_argument("--format", default="mp3", choices=["mp3", "wav", "flac", "opus", "aac", "pcm"])
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--api-url", default=API_URL)
    parser.add_argument("--env", default=".env", help="Optional .env file to load before reading BOSON_API_KEY.")
    parser.add_argument("--dry-run", action="store_true", help="Validate inputs and print redacted JSON payload.")
    args = parser.parse_args()

    load_env(Path(args.env))
    payload = build_payload(args)
    if args.dry_run:
        redacted = dict(payload)
        if "ref_audio" in redacted and len(str(redacted["ref_audio"])) > 120:
            redacted["ref_audio"] = str(redacted["ref_audio"])[:80] + "...[redacted]"
        print(json.dumps(redacted, ensure_ascii=False, indent=2))
        return 0

    api_key = os.environ.get("BOSON_API_KEY")
    if not api_key or api_key == "bai-replace-with-your-key":
        raise SystemExit("BOSON_API_KEY is missing. Set it in the environment or .env.")
    post_audio(api_key, payload, Path(args.output), args.api_url)
    print(str(Path(args.output)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
