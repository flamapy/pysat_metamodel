from flamapy.core.manifest import OperationCapability, PluginManifest
from flamapy.core.models.language_level import LanguageLevel, MajorLevel, MinorLevel

# Costs are estimated milliseconds from the 2026-12-20 calibration: 1,597 models (the SoSyM
# benchmark corpus plus betty synthetic models, 3-18,616 features) on Linux, 300 s cap per step.
# Each value is the 90th percentile of its size bin, counting a failure as the cap, and never
# decreases with the size; the failure curves give the share of the bin that did not finish.
# SAT queries scale to the largest models, so the only limits are on the operations that
# enumerate every configuration. minimum_configuration and t_wise_sampling were not part of that
# run and keep their 2026-11-06 costs (betty models, JHipster and busybox).
# Counting enumerates the configurations: 25% of the models of 26-50 features do not finish.
_ENUMERATION = OperationCapability(
    max_features=30, cost_curve=((25, 21), (30, 300000)), failure_curve=((25, 0.0), (30, 0.25)))

MANIFEST = PluginManifest(
    name='pysat',
    calibration='2026-12-20',
    extension='pysat',
    supported_level=LanguageLevel(MajorLevel.BOOLEAN, {MinorLevel.GROUP_CARDINALITY}),
    transformation_cost_curve=((50, 1), (100, 2), (200, 5), (500, 22), (5000, 110), (10000, 430),
                               (18616, 1000)),
    transformation_failure_curve=((500, 0.0), (18616, 0.02)),
    operations={
        'satisfiable': OperationCapability(
            cost_curve=((50, 1), (100, 2), (200, 3), (500, 15), (1000, 61), (2000, 71),
                        (5000, 200), (10000, 830), (18616, 1500))),
        'satisfiable_configuration': OperationCapability(
            cost_curve=((500, 1), (2000, 4), (5000, 7), (10000, 13), (18616, 170))),
        'core_features': OperationCapability(
            cost_curve=((100, 1), (200, 2), (500, 3), (5000, 76), (10000, 77), (18616, 2400))),
        'dead_features': OperationCapability(
            cost_curve=((100, 1), (200, 2), (500, 3), (5000, 75), (10000, 76), (18616, 2400))),
        'false_optional_features': OperationCapability(
            cost_curve=((100, 1), (200, 3), (500, 20), (2000, 38), (5000, 140), (18616, 450))),
        # Atomic sets: the classes of features with the same value in every configuration,
        # proved with grouped implication queries like the backbone.
        'atomic_sets': OperationCapability(
            cost_curve=((25, 1), (50, 2), (100, 6), (200, 22), (500, 730), (1000, 930),
                        (2000, 1500), (5000, 9300), (10000, 46000), (18616, 300000)),
            failure_curve=((5000, 0.0), (10000, 0.04), (18616, 1.0))),
        'minimum_configuration': OperationCapability(
            cost_curve=((200, 2), (1000, 5), (2000, 30), (5000, 38), (10000, 110))),
        # Pairwise sampling (the only t-wise implementation): 1.2 s at 200 features, 56 s at
        # 500, 6.5 min at 1,000; the 2,000-feature model did not finish within 10 minutes.
        't_wise_sampling': OperationCapability(
            cost_curve=((50, 100), (100, 310), (200, 1200), (500, 56000), (1000, 390000),
                        (2000, 600000))),
        # PySATSampling returns valid configurations, but in the solver's fixed order instead of
        # uniformly at random (BDD sampling is uniform), so it is not the sample the operation
        # promises: approximate, and the planner only takes it on allow_approximate.
        'sampling': OperationCapability(
            exact=False,
            cost_curve=((50, 1), (500, 2), (2000, 6), (5000, 14), (10000, 27), (18616, 1500))),
        # Counting and listing enumerate every configuration: exponential in the number of
        # configurations rather than in the features.
        'configurations_number': _ENUMERATION,
        'configurations': OperationCapability(max_features=30, cost=400),
        'commonality': _ENUMERATION,
    },
)
