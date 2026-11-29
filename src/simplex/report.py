"""Saída do comando `simplex`: o problema lido e a solução, com o `rich`.

.. include:: ../../docs/modulos/simplex.report.md
"""

from rich.console import Group, RenderableType
from rich.rule import Rule
from rich.table import Table
from rich.text import Text

from simplex.display import format_br, format_duration
from simplex.problem import Problem, Solution
from simplex.solver import PivotingRule, Status

__all__ = ["STATUS_LABELS", "solution_report"]

STATUS_LABELS: dict[Status, str] = {
    Status.OPTIMAL: "solução ótima",
    Status.UNBOUNDED: "problema ilimitado",
    Status.INFEASIBLE: "problema inviável",
    Status.ITERATION_LIMIT: "limite de iterações atingido",
}
"""Como cada `simplex.solver.Status` aparece na saída."""

_DIGITS = 4
"""Casas decimais dos valores das variáveis e do objetivo."""


def solution_report(
    *,
    title: str,
    problem: Problem,
    solution: Solution,
    rule: PivotingRule,
    seconds: float,
) -> RenderableType:
    """O relatório de um problema resolvido (veja o módulo)."""
    optimal = solution.status == Status.OPTIMAL
    status = Text.assemble(
        "Status: ",
        (
            STATUS_LABELS[solution.status],
            "bold green" if optimal else "bold red",
        ),
        f" ({solution.status})",
    )
    parts: list[RenderableType] = [
        Rule(f"[bold]{title}[/] · regra: {rule}"),
        Text(str(problem)),
        Text(),
        status,
    ]
    if solution.status == Status.UNBOUNDED:
        infinity = "+∞" if problem.sense == "max" else "-∞"
        parts.append(Text(f"O valor ótimo é {infinity}.", style="red"))
    if optimal and solution.x is not None and solution.objective is not None:
        parts.append(_variables_table(problem=problem, solution=solution))
    parts.append(_totals_table(solution=solution, seconds=seconds))
    return Group(*parts)


def _variables_table(*, problem: Problem, solution: Solution) -> Table:
    """Os valores das variáveis originais na solução ótima."""
    assert solution.x is not None
    table = Table(header_style="bold")
    table.add_column("Variável")
    table.add_column("Valor", justify="right")
    for name, value in zip(problem.variable_names, solution.x, strict=True):
        table.add_row(name, format_br(value=float(value), digits=_DIGITS))
    return table


def _totals_table(*, solution: Solution, seconds: float) -> Table:
    """O valor ótimo, as iterações da Fase 2 e a duração da solução."""
    table = Table(header_style="bold")
    table.add_column("Valor ótimo", justify="right", style="bold green")
    table.add_column("Iterações (Fase 2)", justify="right")
    table.add_column("Simplex", justify="right")
    optimal = solution.status == Status.OPTIMAL
    objective = (
        format_br(value=solution.objective, digits=_DIGITS)
        if optimal and solution.objective is not None
        else "—"
    )
    iterations = (
        str(solution.result.iterations) if solution.result is not None else "—"
    )
    table.add_row(objective, iterations, format_duration(seconds=seconds))
    return table
