from typing import Final


class EndpointsRoutes:
    # Prefijos de Grupos
    HEALTH_CHECKER_GROUP_PREFIX: Final[str] = "/health"
    TASKS_GROUP_PREFIX: Final[str] = "/tasks"

    # Tags para Swagger
    HEALTH_CHECKER_TAG: Final[str] = "Health"
    TASKS_TAG: Final[str] = "Tasks"

    # Endpoints
    STATUS: Final[str] = "/status"
    GENERATE_SINGLE: Final[str] = "/generateSingle"
    UPDATE_IMAGE: Final[str] = "/updateImage"
    OVERWEIGHT_STRESS_TEST: Final[str] = "/OverweightStressTest"
    STYLE_STRESS_TEST: Final[str] = "/StyleStressTest"
    TRAIN: Final[str] = "/train"