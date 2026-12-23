import threading
from typing import Any, Iterator, Optional, cast

from pysat.solvers import Solver

from flamapy.core.operations import Configurations, StreamingOperation
from flamapy.metamodels.configuration_metamodel.models.configuration import Configuration
from flamapy.metamodels.pysat_metamodel.models.pysat_model import PySATModel
from flamapy.metamodels.pysat_metamodel.operations.pysat_commonality import (
    configuration_literals,
)
from flamapy.core.models import VariabilityModel


class PySATConfigurations(Configurations, StreamingOperation):
    """Enumerates every valid configuration, or those that include a partial configuration.

    Supports streaming (``iter_execute`` yields each configuration as the SAT solver
    produces it) and cooperative cancellation (the enumeration loop checks the interrupt
    event set by the execution engine and stops early with a partial result).
    """

    def __init__(self) -> None:
        self.result: list[Configuration] = []
        self._interrupt_event: Optional[threading.Event] = None
        self._partial_configuration: Optional[Configuration] = None

    def set_partial_configuration(self, partial_configuration: Optional[Configuration]) -> None:
        self._partial_configuration = partial_configuration

    def set_interrupt_event(self, event: threading.Event) -> None:
        self._interrupt_event = event

    def get_configurations(self) -> list[Configuration]:
        return self.get_result()

    def get_result(self) -> list[Configuration]:
        return self.result

    def execute(self, model: VariabilityModel) -> 'PySATConfigurations':
        sat_model = cast(PySATModel, model)
        self.result = list(iter_configurations(
            Solver(name='glucose3'), sat_model, self._interrupt_event,
            self._partial_configuration))
        return self

    def iter_execute(self, model: VariabilityModel) -> Iterator[Configuration]:
        sat_model = cast(PySATModel, model)
        self.result = []
        for configuration in iter_configurations(
                Solver(name='glucose3'), sat_model, self._interrupt_event,
                self._partial_configuration):
            self.result.append(configuration)
            yield configuration


def iter_configurations(
    solver: Solver,
    model: PySATModel,
    interrupt_event: Optional[threading.Event] = None,
    partial_configuration: Optional[Configuration] = None,
) -> Iterator[Configuration]:
    try:
        assumptions = (configuration_literals(model, partial_configuration)
                       if partial_configuration is not None else [])
        for clause in model.get_all_clauses():
            solver.add_clause(clause)
        # one model per distinct feature assignment (auxiliary variables projected out)
        for solutions in model.enum_feature_models(solver, assumptions):
            if interrupt_event is not None and interrupt_event.is_set():
                break
            product: dict[Any, bool] = dict.fromkeys(model.selected_features(solutions), True)
            yield Configuration(product)
    finally:
        solver.delete()


def configurations(solver: Solver, model: PySATModel) -> list[Configuration]:
    return list(iter_configurations(solver, model))
