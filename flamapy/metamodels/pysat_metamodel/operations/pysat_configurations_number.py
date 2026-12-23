from typing import Optional, cast

from pysat.solvers import Solver

from flamapy.core.operations import ConfigurationsNumber
from flamapy.metamodels.configuration_metamodel.models.configuration import Configuration
from flamapy.metamodels.pysat_metamodel.models.pysat_model import PySATModel
from flamapy.metamodels.pysat_metamodel.operations.pysat_commonality import (
    configuration_literals,
)
from flamapy.core.models import VariabilityModel


class PySATConfigurationsNumber(ConfigurationsNumber):
    """Counts the configurations, or those that include a partial configuration."""

    def __init__(self) -> None:
        self.products_number = 0
        self._partial_configuration: Optional[Configuration] = None

    def set_partial_configuration(self, partial_configuration: Optional[Configuration]) -> None:
        self._partial_configuration = partial_configuration

    def get_configurations_number(self) -> int:
        return self.products_number

    def get_result(self) -> int:
        return self.get_configurations_number()

    def execute(self, model: VariabilityModel) -> 'PySATConfigurationsNumber':
        model = cast(PySATModel, model)
        assumptions = (configuration_literals(model, self._partial_configuration)
                       if self._partial_configuration is not None else [])

        solver = Solver(name='glucose3', bootstrap_with=model.get_all_clauses().clauses)

        # Counted over the features: models that differ only in auxiliary (Tseytin)
        # variables are one configuration (see PySATModel.enum_feature_models).
        self.products_number = sum(1 for _ in model.enum_feature_models(solver, assumptions))
        solver.delete()
        return self
