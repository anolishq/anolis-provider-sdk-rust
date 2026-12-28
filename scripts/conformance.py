#!/usr/bin/env python3
"""Run the anolis-protocol conformance harness against the provider.

    scripts/conformance.py <provider binary> [harness executable]

Passes only with no failures, and no skips beyond EXPECTED_SKIPS. Without a
harness argument it uses anolis-adpp-conformance from PATH.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

# A skip not listed here fails the run. List one only with the reason the
# harness cannot exercise it on this provider.
# The Rust SDK does not offer capability will (semantics §13) yet, so the
# manifest does not list it and the harness skips its tests.
_NO_WILL = "the Rust SDK does not offer capability will"

EXPECTED_SKIPS: dict[str, str] = {
    "test_will_hello_advertises_supports_will": _NO_WILL,
    "test_will_set_will_observe_accepted": _NO_WILL,
    "test_will_set_will_repeat_accepted": _NO_WILL,
    "test_will_set_will_observe_with_calls_refused": _NO_WILL,
    "test_will_set_will_enforce_refused_in_stage_1": _NO_WILL,
    "test_will_set_will_regime_not_sent_refused[REGIME_LEGACY]": _NO_WILL,
    "test_will_set_will_regime_not_sent_refused[REGIME_UNSPECIFIED]": _NO_WILL,
    "test_will_set_will_lower_regime_refused": _NO_WILL,
    "test_will_set_will_lower_generation_refused": _NO_WILL,
    "test_will_set_will_same_generation_different_will_refused": _NO_WILL,
    "test_will_new_generation_restarts_silence": _NO_WILL,
    "test_will_repeat_set_will_does_not_restart_silence": _NO_WILL,
    "test_will_heartbeat_in_legacy": _NO_WILL,
    "test_will_heartbeat_in_observe": _NO_WILL,
    "test_will_observe_silence_reported_once": _NO_WILL,
    "test_will_observe_second_silence_is_episode_2": _NO_WILL,
}


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print(__doc__, file=sys.stderr)
        return 2
    provider = str(Path(sys.argv[1]).resolve())
    harness = sys.argv[2] if len(sys.argv) == 3 else "anolis-adpp-conformance"
    if "/" in harness:  # the harness runs in a temporary directory, so a relative path must be resolved here
        harness = str(Path(harness).resolve())
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.xml"
        proc = subprocess.run(
            [
                harness,
                "--provider-bin",
                provider,
                "--provider-config",
                str(REPO / "config" / "conformance.yaml"),
                "--provider-profile",
                str(REPO / "config" / "conformance.toml"),
                f"--junitxml={report}",
                "-p",
                "no:cacheprovider",
                "-ra",
            ],
            cwd=tmp,
        )
        cases = list(ET.parse(report).iter("testcase"))
    failed = [c.get("name") for c in cases if c.find("failure") is not None or c.find("error") is not None]
    skipped = {c.get("name") for c in cases if c.find("skipped") is not None}
    unexpected = sorted(skipped - EXPECTED_SKIPS.keys())
    passed = len(cases) - len(skipped) - len(failed)
    print(f"harness against {provider}: {passed} passed, {len(skipped)} skipped, {len(failed)} failed")
    if proc.returncode != 0 or failed:
        print(f"failed: {failed}", file=sys.stderr)
        return 1
    if unexpected:
        print(f"unexpected skips: {unexpected}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
