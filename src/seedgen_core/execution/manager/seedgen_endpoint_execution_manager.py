import uuid
from functools import wraps
from pathlib import Path

from fastapi import Request

from sqlalchemy.ext.asyncio import AsyncSession

from seedgen_core.endpoint.context.execution_context import ExecutionContext
from seedgen_core.endpoint.context.built_in.request_context import RequestContext
from seedgen_core.endpoint.context.built_in.technical_context import TechnicalContext
from seedgen_core.endpoint.context.loaded.endpoint_context import EndpointContext
from seedgen_core.endpoint.errors.raise_technical_seedgen_error import (
    raise_technical_seedgen_error,
)
from seedgen_core.endpoint.errors.seedgen_error import SeedGenError
from seedgen_core.endpoint.actions.seedgen_action import SeedGenAction
from seedgen_core.endpoint.logging.seedgen_logger import SeedGenLogger


class SeedGenEndpointExecutionManager:
    """
    Manages the execution of a seedGen-enabled endpoint.

    The manager does not know or execute business logic.
    Its responsibility is to manage the execution lifecycle and
    provide the runtime information required by seedGen.

    The manager is responsible for:

        - execution context
        - HTTP request context
        - technical execution data
        - exception conversion
        - execution finalization
    """

    def __init__(
        self,
        logger: SeedGenLogger,
        application_root: Path = Path("app"),
    ):
        self.logger = logger
        self.application_root = application_root

    async def execute(
        self,
        func,
        request=None,
        *args,
        **kwargs,
    ):
        """
        Executes a seedGen-enabled endpoint.

        `debug` is an execution-level option provided by the
        client application. It controls how much error information
        may later be exposed by the HTTP error handler.

        The manager does not decide what debug means for the
        client application; it only carries the value through
        the HTTP execution.
        """

        if not isinstance(request, Request):
            raise ValueError(
                "seedgen_endpoint_execution_manager: "
                "request must be a fastapi.Request "
                "provided as a keyword argument."
            )

        # FastAPI has already resolved endpoint dependencies before
        # execution reaches the manager. The manager receives the
        # resulting EndpointContext; it does not authenticate the
        # user or decode the JWT.
        endpoint_context = kwargs.get("endpoint_context")

        if endpoint_context is None:
            endpoint_context = EndpointContext()

        # The application provides the execution environment.
        # It is added here so every endpoint receives the same
        # environment information, regardless of authentication.
        endpoint_context.environment = request.app.state.seedgen_environment

        # The request is the authoritative source for information
        # about the HTTP operation being executed.
        request_context = await RequestContext.snapshot(request)

        # The trace authorization comes from the authenticated
        # endpoint context and is exposed to the exception handler.
        request.state.seedgen_trace = endpoint_context.trace

        # TechnicalContext owns technical information generated
        # during this execution, including the execution timer.
        technical_context = TechnicalContext()

        # Initialize the technical context before endpoint execution.
        # For now, this primarily starts the execution stopwatch so
        # elapsed time can be measured when the execution is finalized.
        technical_context.init()

        # ExecutionContext groups the runtime information associated
        # with this endpoint execution. Debug is intentionally not
        # part of this context because it controls error exposure,
        # not execution itself.
        execution_context = ExecutionContext(
            endpoint_context=endpoint_context,
            request_context=request_context,
            technical_context=technical_context,
        )

        result = None
        error = None

        try:
            # The manager executes the endpoint but does not know
            # anything about its business logic or return value.
            result = await func(
                request=request,
                *args,
                **kwargs,
            )

        except SeedGenError as exc:
            # SeedGen errors are already structured. Retain the error
            # until the technical context has been finalized so the
            # complete execution can be logged.
            error = exc
            error.execution_context = execution_context

        except Exception as exc:
            # Unexpected exceptions must first be converted into the
            # standardized SeedGen technical error.
            #
            # The converted error is retained for the same reason as
            # logical errors: logging must occur only after the
            # technical context has captured the final elapsed time.
            try:
                raise_technical_seedgen_error(
                    exc,
                    application_root=self.application_root,
                )

            except SeedGenError as converted_error:
                error = converted_error
                error.execution_context = execution_context

        finally:
            # Finalize technical execution data regardless of whether
            # the endpoint completed successfully or raised an error.
            #
            # This must happen before logging so both successful
            # actions and errors contain the final elapsed time.
            technical_context.snapshot(request)

        if error is not None:
            # The error is logged after technical finalization so its
            # execution context contains the complete execution data.
            self.logger.log_error(error)
            raise error

        # A successful endpoint execution becomes a SeedGenAction
        # for logging purposes. The action is an internal seedGen
        # record and is never part of the endpoint response contract.
        action = SeedGenAction(
            action_id=str(uuid.uuid4()),
            execution_context=execution_context,
        )

        self.logger.log_action(action)

        return result


def seedgen():
    """
    Integrates an endpoint into the seedGen execution mechanism.

    The decorator is the public semantic interface.
    It coordinates transaction completion when an AsyncSession
    is provided by the endpoint.

    The execution manager remains responsible for execution
    context, exception conversion, and logging.
    """

    def decorator(func):

        @wraps(func)
        async def wrapper(*args, **kwargs):

            request: Request = kwargs.get("request")
            session: AsyncSession = kwargs.get("session")

            logger = request.app.state.seedgen_logger

            manager = SeedGenEndpointExecutionManager(
                logger=logger,
            )

            try:
                result = await manager.execute(
                    func,
                    *args,
                    **kwargs,
                )

                if session is not None:
                    await session.commit()

                return result

            except Exception:
                if session is not None:
                    await session.rollback()

                raise

        # The wrapper is marked with a special attribute so the compiler can identify seedGen endpoints during the compilation process.
        wrapper.__seedgen_endpoint__ = True

        return wrapper

    return decorator
