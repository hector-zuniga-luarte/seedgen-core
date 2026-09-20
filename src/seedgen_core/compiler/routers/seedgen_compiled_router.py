from dataclasses import dataclass

from fastapi import APIRouter


@dataclass(slots=True)
class SeedGenCompiledRouter:

    router: APIRouter
    prefix: str
