"""Exercise the temporary environment path without installing anything."""

from pathlib import Path
import shutil
import subprocess

import pytest


@pytest.mark.parametrize("verbose", ["true", "false"])
@pytest.mark.parametrize("failure", ["upgrade", "dependencies", "none"])
def test_temporary_install(tmp_path: Path, verbose: str, failure: str) -> None:
    """The same guard as the gate wrappers must catch either pip failure."""
    bash = shutil.which("bash")
    if not bash:
        pytest.skip("requires bash")
    common = Path(__file__).parents[2] / "scripts/common.sh"
    harness = """
        set -euo pipefail
        source "$1"
        python3() { mkdir -p "$3/bin"; touch "$3/bin/activate"; }
        pip() {
            case "$*" in
                *--upgrade*) [[ "$FAILURE" != upgrade ]] ;;
                *requirements-dev.txt*) [[ "$FAILURE" != dependencies ]] ;;
                *) return 1 ;;
            esac
        }
        setup_cleanup_trap
        ensure_venv || exit 2
    """
    result = subprocess.run(
        [bash, "-c", harness, "test", str(common)],
        cwd=tmp_path,
        env={"VERBOSE": verbose, "FAILURE": failure, "TMPDIR": str(tmp_path)},
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )
    if failure == "none":
        assert result.returncode == 0, result.stderr
    else:
        assert result.returncode == 2
        assert "Temporary venv created and activated" not in result.stdout
        assert "Error: Failed" in result.stderr
