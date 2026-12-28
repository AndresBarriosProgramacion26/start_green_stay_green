"""Exercise the documentation script without touching the checkout's docs."""

from pathlib import Path
import shutil
import subprocess

import pytest


@pytest.mark.parametrize("args", [(), ("--serve",)])
def test_missing_generators_preserve_docs(
    tmp_path: Path, args: tuple[str, ...]
) -> None:
    """Fail before cleanup or serving if neither generator is installed."""
    bash = shutil.which("bash")
    dirname = shutil.which("dirname")
    if not bash or not dirname:
        pytest.skip("requires bash and dirname")

    scripts = tmp_path / "scripts"
    scripts.mkdir()
    script = scripts / "docs.sh"
    shutil.copyfile(Path(__file__).parents[2] / "scripts/docs.sh", script)
    # Expose only the utilities needed to reach and exercise cleanup.
    for tool in ("dirname", "rm"):
        executable = shutil.which(tool)
        assert executable
        (scripts / tool).symlink_to(executable)
    page = tmp_path / "docs/api/index.html"
    page.parent.mkdir(parents=True)
    page.write_text("existing", encoding="utf-8")

    result = subprocess.run(
        [bash, str(script), *args],
        cwd=tmp_path,
        env={"PATH": str(scripts)},
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )

    assert result.returncode == 1
    assert "Neither pdoc nor mkdocs" in result.stderr
    assert "Documentation generated" not in result.stdout
    assert page.read_text(encoding="utf-8") == "existing"
