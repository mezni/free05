from typing import Protocol, TypeVar


class Command:
    """Marker base class for application commands."""

    __slots__ = ()


class Query:
    """Marker base class for application queries."""

    __slots__ = ()


CommandT = TypeVar("CommandT", bound=Command)
ResultT = TypeVar("ResultT")


class CommandHandler(Protocol[CommandT, ResultT]):
    async def handle(self, command: CommandT) -> ResultT: ...


class QueryHandler(Protocol[CommandT, ResultT]):
    async def handle(self, query: CommandT) -> ResultT: ...
