"""PySATConfigurations and PySATConfigurationsNumber from a partial configuration."""
import pytest

from flamapy.core.exceptions import FlamaException
from flamapy.metamodels.configuration_metamodel.models import Configuration
from flamapy.metamodels.fm_metamodel.transformations import UVLReader
from flamapy.metamodels.pysat_metamodel.operations import (
    PySATConfigurations,
    PySATConfigurationsNumber,
)
from flamapy.metamodels.pysat_metamodel.transformations import FmToPysat

_UVL = """features
    Root
        optional
            A
            B
            C
constraints
    (A & B) | (!A & C)
"""


@pytest.fixture(params=['distributive', 'tseytin'])
def model(request, tmp_path):
    path = tmp_path / 'model.uvl'
    path.write_text(_UVL, encoding='utf-8')
    return FmToPysat(UVLReader(str(path)).transform(), cnf_method=request.param).transform()


def _run(model, partial):
    configurations = PySATConfigurations()
    configurations.set_partial_configuration(partial)
    products = sorted(sorted(c.elements) for c in configurations.execute(model).get_result())
    assert products == sorted(sorted(c.elements) for c in configurations.iter_execute(model))
    number = PySATConfigurationsNumber()
    number.set_partial_configuration(partial)
    assert number.execute(model).get_result() == len(products)
    return products


def _full(elements):
    configuration = Configuration(elements)
    configuration.set_full(True)
    return configuration


@pytest.mark.parametrize('partial, expected', [
    (None, [['A', 'B', 'C', 'Root'], ['A', 'B', 'Root'], ['B', 'C', 'Root'], ['C', 'Root']]),
    (Configuration({}),
     [['A', 'B', 'C', 'Root'], ['A', 'B', 'Root'], ['B', 'C', 'Root'], ['C', 'Root']]),
    (Configuration({'A': True}), [['A', 'B', 'C', 'Root'], ['A', 'B', 'Root']]),
    (Configuration({'A': False, 'B': False}), [['C', 'Root']]),
    (Configuration({'A': True, 'B': False}), []),
    (_full({'Root': True, 'C': True}), [['C', 'Root']]),
    (_full({'Root': True, 'A': True}), [])])
def test_only_the_configurations_that_include_it(model, partial, expected):
    assert _run(model, partial) == expected


def test_an_unknown_feature_is_an_error(model):
    for operation in (PySATConfigurations(), PySATConfigurationsNumber()):
        operation.set_partial_configuration(Configuration({'Z': True}))
        with pytest.raises(FlamaException, match='not in the model: Z'):
            operation.execute(model)
