"""Testes do comando `simplex` e de `simplex.report`."""

import logging
import re
from collections.abc import Iterator
from pathlib import Path

import pytest
from click.testing import CliRunner

from simplex import main
from simplex.logs import PHASE_ONE_LOGGER, RICH_TEXT

EXAMPLES = Path(__file__).parent.parent / "examples"


@pytest.fixture(autouse=True)
def _restore_root_level() -> Iterator[None]:
    """O comando muda o nível do logger raiz e o da Fase 1; volta aos
    níveis anteriores."""
    loggers = [logging.getLogger(), logging.getLogger(PHASE_ONE_LOGGER)]
    levels = [log.level for log in loggers]
    yield
    for log, level in zip(loggers, levels, strict=True):
        log.setLevel(level)


def _run(*args: str) -> str:
    result = CliRunner().invoke(main, list(args))
    assert result.exit_code == 0, result.output
    return result.output


def _value(output: str, name: str) -> str:
    """O valor da variável `name` na tabela da saída."""
    match = re.search(rf"│ {name} +│ +([\d.,-]+) │", output)
    assert match is not None
    return match.group(1)


def _totals(output: str) -> tuple[str, str]:
    """O valor ótimo e as iterações da tabela de totais."""
    match = re.search(r"│ +([\d.,—-]+) │ +([\d—]+) │ +[\d,]+ m?s │", output)
    assert match is not None
    return match.group(1), match.group(2)


@pytest.mark.parametrize("rule", ["bland", "lexicographic", "LEXICOGRAPHIC"])
def test_solves_example(rule: str) -> None:
    """O exemplo pequeno tem ótimo x = (4, 0), com valor 12."""
    output = _run(str(EXAMPLES / "pequeno.toml"), "--rule", rule)
    assert f"pequeno.toml · regra: {rule.lower()}" in output
    assert "max   3 x1 + 2 x2" in output
    assert "Status: solução ótima (optimal)" in output
    assert (_value(output, "x1"), _value(output, "x2")) == ("4,0000", "0,0000")
    assert _totals(output)[0] == "12,0000"


def test_infeasible_example() -> None:
    output = _run(str(EXAMPLES / "inviavel.toml"))
    assert "Status: problema inviável (infeasible)" in output
    assert "Variável" not in output
    assert _totals(output) == ("—", "—")


def test_unbounded_example() -> None:
    output = _run(str(EXAMPLES / "ilimitado.toml"))
    assert "Status: problema ilimitado (unbounded)" in output
    assert "O valor ótimo é +∞." in output
    assert "Variável" not in output


@pytest.mark.parametrize(
    ("args", "level", "shows_phase_one"),
    [
        ([], logging.INFO, False),
        (["--debug"], logging.DEBUG, False),
        (["--debug", "--phase-one"], logging.DEBUG, True),
    ],
)
def test_debug_logs_tableaux(
    caplog: pytest.LogCaptureFixture,
    args: list[str],
    level: int,
    shows_phase_one: bool,
) -> None:
    with caplog.at_level(logging.DEBUG):
        _run(str(EXAMPLES / "pequeno.toml"), *args)
        assert logging.getLogger().level == level
    names = {r.name for r in caplog.records if hasattr(r, RICH_TEXT)}
    assert ("simplex.solver" in names) == (level == logging.DEBUG)
    assert (PHASE_ONE_LOGGER in names) == shows_phase_one


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ('sense = "max"\nc = [1]\n', "constraints"),
        ("sense =\n", "Invalid value"),
        (
            'c = [1, 2]\n[[constraints]]\ncoefs = [1]\nsense = "<="\nrhs = 1\n',
            "1 validation error",
        ),
    ],
)
def test_rejects_invalid_problem(
    tmp_path: Path, content: str, message: str
) -> None:
    path = tmp_path / "ruim.toml"
    path.write_text(content)
    result = CliRunner().invoke(main, [str(path)])
    assert result.exit_code == 1
    assert "ruim.toml não descreve um problema válido" in result.output
    assert message in result.output


@pytest.mark.parametrize(
    "args",
    [
        [],
        ["nao_existe.toml"],
        [str(EXAMPLES / "pequeno.toml"), "-r", "dantzig"],
    ],
)
def test_rejects_bad_arguments(args: list[str]) -> None:
    assert CliRunner().invoke(main, args).exit_code == 2


def test_help_mentions_options() -> None:
    output = _run("--help")
    for option in ("--rule", "--max-iterations", "--debug", "--phase-one"):
        assert option in output
