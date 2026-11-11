from inspect import signature

from fastapi import Request


class SeedGenEndpointContractValidator:

    @staticmethod
    def validate(endpoint_function) -> None:

        # Only endpoints explicitly managed by seedGen
        # must comply with the seedGen execution contract.
        if not getattr(
            endpoint_function,
            "__seedgen_endpoint__",
            False,
        ):
            return

        parameters = signature(endpoint_function).parameters

        request_parameter = parameters.get("request")

        if request_parameter is None:
            raise ValueError(
                "Invalid seedGen endpoint contract: "
                "the endpoint must declare a 'request' parameter."
            )

        if request_parameter.annotation is not Request:
            raise ValueError(
                "Invalid seedGen endpoint contract: "
                "the 'request' parameter must be annotated "
                "as fastapi.Request."
            )
