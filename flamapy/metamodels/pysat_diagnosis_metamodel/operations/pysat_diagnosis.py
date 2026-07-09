from typing import Tuple

from flamapy.metamodels.pysat_diagnosis_metamodel.models import DiagnosisModel
from flamapy.core.operations.descriptor import OperationDescriptor, Input
from . import PySATAbstractIdentifier
from .diagnosis.checker import ConsistencyChecker
from flamapy.core.reasoning.hsdag.hsdag import HSDAG
from flamapy.core.reasoning.hsdag.labeler.fastdiag_labeler import (
    FastDiagParameters,
    FastDiagLabeler,
)


class PySATDiagnosis(PySATAbstractIdentifier):
    """
    An operation that computes diagnoses and conflict sets
    using the combination of HSDAG and FastDiag algorithms.
    Four optional inputs:
    - configuration - a configuration to be diagnosed
    - test_case - a test case to be used for diagnosis
    - max_diagnoses - specify the maximum number of diagnoses to be computed
    - max_depth - specify the maximum depth of the HSDAG to be computed
    """

    facade = OperationDescriptor(
        doc=(
            'Returns a list of diagnoses explaining why a configuration is not valid\n'
            'against the feature model: each diagnosis is a minimal set of constraints\n'
            'whose removal would resolve the inconsistency. Requires the pysat_diagnosis\n'
            'plugin.\n'
            '\n'
            '``configuration_path`` accepts a configuration file path, a ``{feature:\n'
            'value}`` mapping, or a Configuration object. ``test_case_path`` is optional\n'
            'and, when given, diagnoses against that expected outcome instead; it accepts\n'
            'the same input types.'
        ),
        returns='Union[None, List[str]]',
        name='diagnosis', operation='PySATDiagnosis', default_backend='pysat_diagnosis',
        inputs=(
            Input('configuration_path', str, required=True, kind='configuration',
                  setter='set_configuration'),
            Input('test_case_path', str, default=None, kind='configuration',
                  setter='set_test_case'),
            Input('max_diagnoses', int, default=None, setter='set_max_diagnoses'),
        ),
    )

    def __init__(self) -> None:
        super().__init__()
        self.max_diagnoses = -1  # -1 means no limit

    def set_max_diagnoses(self, max_diagnoses: int) -> None:
        self.max_diagnoses = max_diagnoses

    def prepare_hsdag(self, model: DiagnosisModel) -> Tuple[ConsistencyChecker, HSDAG]:
        # transform model to diagnosis model
        model.prepare_diagnosis_task(configuration=self.configuration, test_case=self.test_case)

        set_c = model.get_c()

        checker = ConsistencyChecker(self.solver_name, model.get_kb())
        parameters = FastDiagParameters(set_c, [], model.get_b())
        labeler = FastDiagLabeler(checker, parameters)

        hsdag = HSDAG(labeler)
        hsdag.max_number_diagnoses = self.max_diagnoses
        hsdag.max_depth = self.max_depth

        return checker, hsdag

    def set_result_messages(self, cs_mess: str, diag_mess: str) -> None:
        self.result_messages.append(diag_mess)
        self.result_messages.append(cs_mess)
