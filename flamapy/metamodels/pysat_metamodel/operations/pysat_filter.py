from typing import Any, cast

from pysat.solvers import Solver

from flamapy.metamodels.configuration_metamodel.models.configuration import Configuration
from flamapy.core.operations import Filter
from flamapy.core.operations.descriptor import OperationDescriptor, Input
from flamapy.metamodels.pysat_metamodel.models.pysat_model import PySATModel
from flamapy.metamodels.pysat_metamodel.operations.pysat_commonality import (
    configuration_literals,
)
from flamapy.core.models import VariabilityModel


class PySATFilter(Filter):
    facade = OperationDescriptor(
        doc=(
            'This operation selects a subset of the products of a product line based on\n'
            'certain criteria. For example, you might filter the products to only include\n'
            'those that contain a certain feature.\n'
            '\n'
            '``configuration_path`` accepts a configuration file path, a ``{feature:\n'
            'value}`` mapping, or a Configuration object.'
        ),
        returns='Union[None, List[Configuration]]',
        name='filter', operation='PySATFilter', default_backend='sat',
        inputs=(Input('configuration_path', str, required=True, kind='configuration',
                      setter='set_configuration'),),
    )

    def __init__(self) -> None:
        self.filter_products: list[list[Any]] = []
        self.configuration = Configuration({})

    def get_filter_products(self) -> list[list[Any]]:
        return self.filter_products

    def get_result(self) -> list[list[Any]]:
        return self.get_filter_products()

    def set_configuration(self, configuration: Configuration) -> None:
        self.configuration = configuration

    def execute(self, model: VariabilityModel) -> 'PySATFilter':
        model = cast(PySATModel, model)
        assumptions = configuration_literals(model, self.configuration)
        solver = Solver(name='glucose3', bootstrap_with=model.get_all_clauses().clauses)

        # Products are reported over the features: auxiliary (Tseytin) variables are neither
        # listed nor allowed to split one product into several.
        self.filter_products = [model.selected_features(solution)
                                for solution in model.enum_feature_models(solver, assumptions)]
        solver.delete()
        return self
