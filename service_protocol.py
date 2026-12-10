from typing import Protocol

from astrbot.api.star import service_contract


@service_contract("screen-text")
class ScreenService(Protocol):
    """Advisory structural screening for an explicit call inside AstrBot."""

    async def screen(self, text: str) -> dict[str, str | bool | None]:
        """Screen one nonblank string with at most 4,000 Unicode code points.

        Return structural outcome and behavioral coverage without input text.
        Callers decide whether to use the text. No model, file, or network
        operation is performed.
        """
        ...
