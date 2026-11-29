"""Implementação própria do método simplex, seguindo as aulas de SME0211.

.. include:: ../../docs/modulos/simplex.md
"""

import logging
import time
import tomllib
from pathlib import Path

import click
from pydantic import ValidationError
from rich.console import Console

from . import defaults, display, logs, problem, report, solver, tableau
from .logs import Handler, configure_logging
from .problem import (
    Constraint,
    ConstraintSense,
    ObjectiveSense,
    Problem,
    Solution,
    StandardForm,
)
from .solver import (
    PivotingRule,
    Result,
    Solver,
    Status,
)
from .tableau import Tableau

__all__ = [
    "Constraint",
    "ConstraintSense",
    "Handler",
    "ObjectiveSense",
    "PivotingRule",
    "Problem",
    "Result",
    "Solution",
    "Solver",
    "StandardForm",
    "Status",
    "Tableau",
    "configure_logging",
    "defaults",
    "display",
    "logs",
    "problem",
    "report",
    "solver",
    "tableau",
]

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    datefmt="[%X]",
    handlers=[Handler(rich_tracebacks=True, markup=True)],
)


@click.command()
@click.argument(
    "path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
@click.option(
    "-r",
    "--rule",
    type=click.Choice(list(PivotingRule), case_sensitive=False),
    default=PivotingRule.BLAND.value,
    show_default=True,
    help="Regra anticiclagem: bland ou lexicographic.",
)
@click.option(
    "--max-iterations",
    type=click.IntRange(min=1),
    default=defaults.MAX_ITERATIONS,
    show_default=True,
    help="Número máximo de trocas de base em cada fase.",
)
@click.option(
    "--debug",
    is_flag=True,
    help=(
        "Mostra também os logs de DEBUG, com o tableau de cada iteração "
        "do simplex (variável que entra, que sai e pivô em destaque)."
    ),
)
@click.option(
    "--phase-one",
    is_flag=True,
    help="Com --debug, mostra também os tableaux da Fase 1.",
)
def main(
    *,
    path: Path,
    rule: PivotingRule,
    max_iterations: int,
    debug: bool,
    phase_one: bool,
) -> None:
    """Lê um problema de otimização linear de um arquivo TOML e o resolve
    com o método simplex em duas fases.

    O arquivo segue o formato de `Problem.from_toml`: `sense` ("min" ou
    "max"), `c`, `names` (opcional) e uma tabela `[[constraints]]` por
    restrição, com `coefs`, `sense` ("<=", ">=" ou "==") e `rhs`. Veja
    examples/pequeno.toml. Mostra o problema, o status, os valores das
    variáveis e o valor ótimo.
    """
    # A docstring acima é a ajuda do comando (`simplex --help`). Veja
    # `simplex.report`.
    configure_logging(debug=debug, phase_one=phase_one)
    try:
        lp = Problem.from_toml(path=path)
    except (tomllib.TOMLDecodeError, ValidationError) as error:
        raise click.ClickException(
            f"{path} não descreve um problema válido:\n{error}"
        ) from error
    rule = PivotingRule(rule)
    start = time.perf_counter()
    solution = lp.solve(solver=Solver(rule=rule, max_iterations=max_iterations))
    elapsed = time.perf_counter() - start
    console = Console()
    console.print()
    console.print(
        report.solution_report(
            title=path.name,
            problem=lp,
            solution=solution,
            rule=rule,
            seconds=elapsed,
        )
    )


if __name__ == "__main__":
    main()
