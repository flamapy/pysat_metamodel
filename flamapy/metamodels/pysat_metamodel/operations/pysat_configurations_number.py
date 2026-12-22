from typing import cast

from pysat.solvers import Solver

from flamapy.core.operations import ConfigurationsNumber
from flamapy.metamodels.pysat_metamodel.models.pysat_model import PySATModel
from flamapy.core.models import VariabilityModel


class PySATConfigurationsNumber(ConfigurationsNumber):

    def __init__(self) -> None:
        self.products_number = 0

    def get_configurations_number(self) -> int:
        return self.products_number

    def get_result(self) -> int:
        return self.get_configurations_number()

    def execute(self, model: VariabilityModel) -> 'PySATConfigurationsNumber':
        model = cast(PySATModel, model)

        solver = Solver(name='glucose3', bootstrap_with=model.get_all_clauses().clauses)

        # Counted over the features: models that differ only in auxiliary (Tseytin)
        # variables are one configuration (see PySATModel.enum_feature_models).
        self.products_number = sum(1 for _ in model.enum_feature_models(solver))
        solver.delete()
        return self
