"""Tests for the core detection logic."""

import logging
import os

import pytest

from isthisai import IsThisAiError, ProcessTableError, is_this_ai, detect


def test_clean_environment_and_chain_are_not_ai(plain_table):
    result = detect(env={}, processes=plain_table, pid=200)
    assert result.is_ai is False
    assert result.harnesses == ()


@pytest.mark.parametrize(
    ("env", "harness"),
    [
        ({"OPENCODE": "1"}, "OpenCode"),
        ({"OPENCODE_SESSION_ID": "ses_abc"}, "OpenCode"),
        ({"AI_AGENT": "opencode"}, "OpenCode"),
        ({"AI_AGENT": "OpenCode"}, "OpenCode"),
        ({"GOOSE_TERMINAL": "1"}, "goose"),
        ({"AGENT": "goose"}, "goose"),
        ({"AGENT": "Goose"}, "goose"),
        ({"AGENT_SESSION_ID": "20260217_5"}, "goose"),
        ({"AI_AGENT": "pi"}, "Pi"),
        ({"PI_CODING_AGENT": "true"}, "Pi"),
        ({"PI_SESSION_ID": "pi_abc"}, "Pi"),
        ({"PI_SESSION_FILE": "/tmp/sessions/pi.jsonl"}, "Pi"),
        ({"AGENT": "1"}, "ai-agent"),
        ({"AI_AGENT": "brand-new-agent"}, "ai-agent"),
    ],
)
def test_environment_markers(plain_table, env, harness):
    result = detect(env=env, processes=plain_table, pid=200)
    assert result.is_ai is True
    assert harness in result.harnesses


@pytest.mark.parametrize(
    "env",
    [
        # User configuration of a harness is not agent context.
        {
            "OPENCODE_HOME": "/home/user",
            "OPENCODE_TERMINAL": "1",
            "OPENCODE_VERSION": "2.2.6",
        },
        {"GOOSE_PROVIDER": "anthropic", "GOOSE_MODEL": "claude"},
        {"PI_OFFLINE": "1", "PI_SKIP_VERSION_CHECK": "1"},
        # Empty values count as unset.
        {"OPENCODE": "", "GOOSE_TERMINAL": "", "PI_CODING_AGENT": ""},
        # Unrelated variables.
        {"HOME": "/home/user", "PATH": "/usr/bin"},
    ],
)
def test_unrelated_environment_is_not_ai(plain_table, env):
    result = detect(env=env, processes=plain_table, pid=200)
    assert result.is_ai is False


def test_opencode_process_in_chain_is_detected(plain_table, make_process):
    table = dict(plain_table)
    table[50] = make_process(50, 1, "opencode", "opencode serve --hostname 0.0.0.0")
    table[100] = make_process(100, 50, "bash", "bash -c true")
    result = detect(env={}, processes=table, pid=200)
    assert result.is_ai is True
    assert result.harnesses == ("OpenCode",)


def test_opencode_script_in_chain_is_detected(plain_table, make_process):
    table = dict(plain_table)
    table[50] = make_process(50, 1, "bun", "bun /usr/local/bin/opencode")
    table[100] = make_process(100, 50, "bash", "bash -c true")
    result = detect(env={}, processes=table, pid=200)
    assert result.harnesses == ("OpenCode",)


def test_goose_process_in_chain_is_detected(plain_table, make_process):
    table = dict(plain_table)
    table[50] = make_process(50, 1, "goose", "goose run")
    table[100] = make_process(100, 50, "bash", "bash -c true")
    result = detect(env={}, processes=table, pid=200)
    assert result.harnesses == ("goose",)


def test_pi_process_detected_via_package_path(plain_table, make_process):
    table = dict(plain_table)
    table[50] = make_process(
        50,
        1,
        "node",
        "node /usr/lib/node_modules/@earendil-works/pi-coding-agent/index.js",
    )
    table[100] = make_process(100, 50, "bash", "bash -c true")
    result = detect(env={}, processes=table, pid=200)
    assert result.harnesses == ("Pi",)


def test_pi_process_detected_via_script(plain_table, make_process):
    table = dict(plain_table)
    table[50] = make_process(50, 1, "node", "node /usr/local/bin/pi")
    table[100] = make_process(100, 50, "bash", "bash -c true")
    result = detect(env={}, processes=table, pid=200)
    assert result.harnesses == ("Pi",)


def test_pi_file_as_editor_argument_is_ignored(plain_table, make_process):
    table = dict(plain_table)
    table[50] = make_process(50, 1, "vim", "vim pi")
    table[100] = make_process(100, 50, "bash", "bash -c true")
    result = detect(env={}, processes=table, pid=200)
    assert result.is_ai is False


def test_siblings_are_ignored(plain_table, make_process):
    # A harness running elsewhere on the host is not our context.
    table = dict(plain_table)
    table[999] = make_process(999, 1, "opencode", "opencode serve")
    result = detect(env={}, processes=table, pid=200)
    assert result.is_ai is False


def test_missing_parent_stops_the_walk(plain_table):
    table = dict(plain_table)
    del table[1]
    result = detect(env={}, processes=table, pid=200)
    assert result.is_ai is False


def test_cycle_in_parent_chain_does_not_loop_forever(make_process):
    table = {
        1: make_process(1, 2, "bash", "bash"),
        2: make_process(2, 1, "bash", "bash"),
    }
    result = detect(env={}, processes=table, pid=1)
    assert result.is_ai is False


def test_environment_and_process_results_combine(plain_table, make_process):
    table = dict(plain_table)
    table[50] = make_process(50, 1, "goose", "goose run")
    table[100] = make_process(100, 50, "bash", "bash -c true")
    result = detect(env={"OPENCODE": "1"}, processes=table, pid=200, all=True)
    assert result.harnesses == ("OpenCode", "goose")


def test_detection_stops_at_the_first_match(plain_table):
    env = {"OPENCODE": "1", "PI_CODING_AGENT": "true"}
    result = detect(env=env, processes=plain_table, pid=200)
    assert result.harnesses == ("OpenCode",)


def test_all_reports_every_match(plain_table):
    env = {"OPENCODE": "1", "PI_CODING_AGENT": "true"}
    result = detect(env=env, processes=plain_table, pid=200, all=True)
    assert result.harnesses == ("OpenCode", "Pi")


def test_fallback_is_not_reported_next_to_a_specific_match(plain_table):
    env = {"AI_AGENT": "opencode"}
    result = detect(env=env, processes=plain_table, pid=200)
    assert result.harnesses == ("OpenCode",)
    result = detect(env=env, processes=plain_table, pid=200, all=True)
    assert result.harnesses == ("OpenCode",)


def test_fallback_is_reported_when_nothing_specific_matches(plain_table):
    result = detect(env={"AGENT": "1"}, processes=plain_table, pid=200, all=True)
    assert result.harnesses == ("ai-agent",)


def test_mode_env_only_ignores_the_process_table(plain_table, make_process):
    table = dict(plain_table)
    table[50] = make_process(50, 1, "opencode", "opencode serve")
    table[100] = make_process(100, 50, "bash", "bash -c true")
    result = detect(env={}, processes=table, pid=200, modes=("env",))
    assert result.is_ai is False


def test_mode_proc_only_ignores_the_environment(plain_table, make_process):
    # The environment identifies OpenCode, but the table is clean.
    result = detect(
        env={"OPENCODE": "1"}, processes=plain_table, pid=200, modes=("proc",)
    )
    assert result.is_ai is False
    # The table identifies OpenCode, and the environment is clean.
    table = dict(plain_table)
    table[50] = make_process(50, 1, "opencode", "opencode serve")
    table[100] = make_process(100, 50, "bash", "bash -c true")
    result = detect(env={}, processes=table, pid=200, modes=("proc",))
    assert result.harnesses == ("OpenCode",)


def test_reversed_modes_check_the_process_table_first(plain_table, caplog):
    caplog.set_level(logging.INFO, logger="isthisai")
    detect(env={}, processes=plain_table, pid=200, modes=("proc", "env"))
    lines = [r.getMessage() for r in caplog.records if r.levelno == logging.INFO]
    assert lines.index("checking the process table for OpenCode") < lines.index(
        "checking environment variables for OpenCode"
    )


def test_reversed_modes_skip_the_environment_after_a_process_match(
    plain_table, make_process, caplog
):
    caplog.set_level(logging.INFO, logger="isthisai")
    table = dict(plain_table)
    table[50] = make_process(50, 1, "opencode", "opencode serve")
    table[100] = make_process(100, 50, "bash", "bash -c true")
    result = detect(
        env={"OPENCODE": "1"}, processes=table, pid=200, modes=("proc", "env")
    )
    assert result.harnesses == ("OpenCode",)
    lines = [r.getMessage() for r in caplog.records if r.levelno == logging.INFO]
    assert "checking the process table for OpenCode" in lines
    assert "checking environment variables for OpenCode" not in lines


def test_mode_env_proc_is_the_default_order(plain_table, caplog):
    caplog.set_level(logging.INFO, logger="isthisai")
    detect(env={}, processes=plain_table, pid=200, modes=("env", "proc"))
    lines = [r.getMessage() for r in caplog.records if r.levelno == logging.INFO]
    assert lines.index("checking environment variables for OpenCode") < lines.index(
        "checking the process table for OpenCode"
    )


def test_duplicate_modes_are_tested_once(plain_table, caplog):
    caplog.set_level(logging.INFO, logger="isthisai")
    detect(env={}, processes=plain_table, pid=200, modes=("env", "env"))
    lines = [r.getMessage() for r in caplog.records if r.levelno == logging.INFO]
    assert lines.count("checking environment variables for OpenCode") == 1
    assert not any("process table" in line for line in lines)


def test_unknown_mode_raises(plain_table):
    with pytest.raises(ValueError, match="unknown detection mode"):
        detect(env={}, processes=plain_table, pid=200, modes=("bogus",))


def test_exclude_turns_off_a_detector(plain_table):
    result = detect(
        env={"GOOSE_TERMINAL": "1"},
        processes=plain_table,
        pid=200,
        exclude=("goose",),
    )
    assert result.is_ai is False


def test_exclude_matches_names_case_insensitively(plain_table):
    for name in ("GOOSE", "Goose", "goose"):
        result = detect(
            env={"GOOSE_TERMINAL": "1"},
            processes=plain_table,
            pid=200,
            exclude=(name,),
        )
        assert result.is_ai is False


def test_exclude_turns_off_several_detectors(plain_table):
    env = {"GOOSE_TERMINAL": "1", "PI_CODING_AGENT": "true"}
    result = detect(
        env=env, processes=plain_table, pid=200, exclude=("goose", "pi")
    )
    assert result.is_ai is False


def test_exclude_leaves_the_other_detectors_on(plain_table):
    env = {"GOOSE_TERMINAL": "1", "OPENCODE": "1"}
    result = detect(
        env=env, processes=plain_table, pid=200, exclude=("goose",)
    )
    assert result.harnesses == ("OpenCode",)


def test_exclude_disables_the_generic_fallback(plain_table):
    result = detect(
        env={"AGENT": "1"},
        processes=plain_table,
        pid=200,
        exclude=("ai-agent",),
    )
    assert result.is_ai is False


def test_exclude_applies_when_testing_all_agents(plain_table):
    env = {"OPENCODE": "1", "PI_CODING_AGENT": "true"}
    result = detect(
        env=env, processes=plain_table, pid=200, all=True, exclude=("pi",)
    )
    assert result.harnesses == ("OpenCode",)


def test_excluded_detector_is_never_tested(plain_table, caplog):
    caplog.set_level(logging.DEBUG, logger="isthisai")
    detect(
        env={"GOOSE_TERMINAL": "1"},
        processes=plain_table,
        pid=200,
        exclude=("goose",),
    )
    assert "skipping excluded detector goose" in caplog.text
    assert "checking environment variables for goose" not in caplog.text


def test_unknown_exclusion_raises(plain_table):
    with pytest.raises(ValueError, match="unknown detector name"):
        detect(env={}, processes=plain_table, pid=200, exclude=("bogus",))


def test_env_only_mode_does_not_read_the_process_table(monkeypatch):
    def _boom():
        raise AssertionError("the process table must not be read")

    monkeypatch.setattr("isthisai.detection.read_process_table", _boom)
    result = detect(env={"OPENCODE": "1"}, modes=("env",))
    assert result.harnesses == ("OpenCode",)
    result = detect(env={}, modes=("env",))
    assert result.is_ai is False


def test_is_this_ai_accepts_modes(monkeypatch):
    monkeypatch.setattr(os, "environ", {"OPENCODE": "1"})
    monkeypatch.setattr("isthisai.detection.read_process_table", lambda: {})
    assert is_this_ai(modes=("env",)) is True
    with pytest.raises(ValueError):
        is_this_ai(modes=("bogus",))


def test_is_this_ai_accepts_exclusions(monkeypatch):
    monkeypatch.setattr(os, "environ", {"OPENCODE": "1"})
    monkeypatch.setattr("isthisai.detection.read_process_table", lambda: {})
    assert is_this_ai(exclude=("OpenCode",)) is False
    assert is_this_ai(exclude=("goose",)) is True
    with pytest.raises(ValueError):
        is_this_ai(exclude=("bogus",))


def test_is_this_ai_returns_false_outside_a_harness(monkeypatch):
    monkeypatch.setattr(os, "environ", {"HOME": "/home/user"})
    monkeypatch.setattr("isthisai.detection.read_process_table", lambda: {})
    assert is_this_ai() is False


def test_is_this_ai_raises_when_process_table_is_unavailable(monkeypatch):
    monkeypatch.setattr(os, "environ", {"HOME": "/home/user"})

    def _boom():
        raise ProcessTableError("no /proc, no ps")

    monkeypatch.setattr("isthisai.detection.read_process_table", _boom)
    with pytest.raises(ProcessTableError):
        is_this_ai()


def test_process_table_error_is_an_isthisai_error():
    assert issubclass(ProcessTableError, IsThisAiError)
