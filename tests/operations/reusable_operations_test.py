"""An operation object can be executed more than once (flamapy/pysat_metamodel#63)."""
import pytest

from flamapy.metamodels.configuration_metamodel.models.configuration import Configuration
from flamapy.metamodels.fm_metamodel.transformations import UVLReader
from flamapy.metamodels.pysat_metamodel.operations import (
    PySATConfigurations, PySATConfigurationsNumber, PySATFalseOptionalFeatures, PySATFilter,
    PySATSampling, PySATSatisfiable, PySATSatisfiableConfiguration)
from flamapy.metamodels.pysat_metamodel.transformations import FmToPysat


@pytest.fixture(name='model')
def _model(tmp_path):
    path = tmp_path / 'm.uvl'
    path.write_text('features\n    R\n        optional\n            A\n            B\n'
                    'constraints\n    A => B\n')
    return FmToPysat(UVLReader(str(path)).transform()).transform()


@pytest.mark.parametrize('operation_class', [
    PySATConfigurations, PySATConfigurationsNumber, PySATFalseOptionalFeatures, PySATFilter,
    PySATSampling, PySATSatisfiable, PySATSatisfiableConfiguration])
def test_a_second_execution_gives_the_same_result(model, operation_class):
    operation = operation_class()
    if operation_class is PySATSampling:
        operation.set_sample_size(2)
    first = operation.execute(model).get_result()
    assert operation.execute(model).get_result() == first


def test_a_new_configuration_can_be_set_between_executions(model):
    operation = PySATSatisfiableConfiguration()
    results = []
    for elements in ({'A': True}, {'A': True, 'B': False}, {'B': True}):
        operation.set_configuration(Configuration(elements))
        results.append(operation.execute(model).get_result())
    assert results == [True, False, True]
