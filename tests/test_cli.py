import subprocess
import sys
from pathlib import Path

QUAKE_DESK = Path(sys.executable).parent / "quake-desk"  # the script uv installs from [project.scripts]


def test_the_installed_command_explains_itself():
    result = subprocess.run([QUAKE_DESK, "--help"], capture_output=True, text=True)
    assert result.returncode == 0
    assert result.stdout.startswith("usage: quake-desk")
