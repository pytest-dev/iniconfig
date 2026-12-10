"""Azure SQL 40615 probe: can an Azure datacenter egress (this runner) get in?

Builds its own venv so it works regardless of the surrounding tox/uv test env.
Fails on purpose so pytest always prints the whole probe output.
"""

# pylint: disable=all
import os
import subprocess
import venv


def test_azure_sql_40615_probe():
    """Install pytds in an isolated venv, run the probe, surface all output."""
    vdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_azsqlvenv")
    if not os.path.exists(vdir):
        venv.create(vdir, with_pip=True)
    bindir = "Scripts" if os.name == "nt" else "bin"
    py = "python.exe" if os.name == "nt" else "python"
    pybin = os.path.join(vdir, bindir, py)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    subprocess.run([pybin, "-m", "pip", "install", "-q", "python-tds"], check=False)
    proc = subprocess.run(
        [pybin, os.path.join(root, "azsql_probe.py")],
        capture_output=True,
        text=True,
        check=False,
        cwd=root,
    )
    blob = proc.stdout + "\n---stderr---\n" + proc.stderr
    print(blob)
    if "RESULT: LOGIN_OK" in proc.stdout:
        assert False, "PROBE_RESULT=LOGIN_OK\n" + blob
    assert False, "PROBE_RESULT=LOGIN_BLOCKED_OR_FAILED\n" + blob
