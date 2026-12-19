"""Tests for the library-only installation, without the ``cli`` extra.

The tests only assert when ``click`` is not installed, which is the
case in the tox ``library`` environment. Elsewhere they skip, because
the library-only installation cannot be observed there.
"""

import importlib.util
import os
import shutil
import subprocess
import sys

import pytest

import isthisai
from isthisai import __main__ as main_module
from isthisai import detection as detection_module
from isthisai import is_this_ai


def _skip_when_click_is_installed():
    """Skip unless ``click`` is absent, as in the ``library`` testenv."""
    if importlib.util.find_spec("click") is not None:
        pytest.skip("click is installed; the library testenv runs these tests")


def test_the_library_imports_and_runs_without_click(monkeypatch):
    _skip_when_click_is_installed()
    monkeypatch.setattr(os, "environ", {"HOME": "/home/user"})
    monkeypatch.setattr(detection_module, "read_process_table", lambda: {})
    assert is_this_ai() is False
    assert isthisai.detect(env={}, processes={}).is_ai is False


@pytest.mark.parametrize("name", ["isthisai", "is-this-ai"])
def test_the_cli_scripts_report_how_to_install(name):
    _skip_when_click_is_installed()
    script = shutil.which(name)
    if script is None:
        pytest.skip(f"the {name} script is not on PATH")
    result = subprocess.run([script], capture_output=True, text=True)
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr.startswith(f"{name}: ")
    assert "requires the click package" in result.stderr
    assert main_module._INSTALL_HINT in result.stderr


def test_python_minus_m_reports_the_same_as_the_script():
    _skip_when_click_is_installed()
    script = shutil.which(isthisai.__name__)
    if script is None:
        pytest.skip("the isthisai script is not on PATH")
    as_module = subprocess.run(
        [sys.executable, "-m", isthisai.__name__],
        capture_output=True,
        text=True,
    )
    as_script = subprocess.run([script], capture_output=True, text=True)
    assert as_module.returncode == as_script.returncode == 2
    assert as_module.stdout == ""
    assert as_module.stderr == as_script.stderr
