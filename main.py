from __future__ import annotations

import json

from astrbot.api.star import Context, Star
from astrbot.api.web import error_response, json_response, request
from astrbot.core.workspace import API_KEY_USERNAME_PREFIX
from little_canary.pipeline import SecurityPipeline

from .service_protocol import ScreenService

PLUGIN_NAME = "astrbot_plugin_little_canary"
SCREEN_ROUTE = f"/{PLUGIN_NAME}/screen"
MAX_CHARS = 4_000
MAX_BODY_BYTES = MAX_CHARS * 12 + 64


class StructuralScreen(ScreenService):
    def __init__(self) -> None:
        self._pipeline = SecurityPipeline(
            mode="block",
            enable_canary=False,
            max_input_length=MAX_CHARS,
        )

    async def screen(self, text: str) -> dict[str, str | bool | None]:
        if not isinstance(text, str) or len(text) > MAX_CHARS or not text.strip():
            return self._result("unsupported", "unexercised")
        try:
            text.encode("utf-8")
        except UnicodeEncodeError:
            return self._result("unsupported", "unexercised")
        try:
            verdict = self._pipeline.check(text)
        except Exception:  # noqa: BLE001  Boundary responses omit scanner exception text.
            return self._result("unavailable", "degraded", degraded=True)
        return self._result(
            "no_finding" if verdict.safe else "hold",
            "unexercised",
            structural_status="clear" if verdict.safe else "finding",
        )

    @staticmethod
    def _result(
        outcome: str,
        coverage: str,
        *,
        structural_status: str = "not_completed",
        degraded: bool = False,
    ) -> dict[str, str | bool | None]:
        return {
            "outcome": outcome,
            "coverage": coverage,
            "structural_status": structural_status,
            "degraded": degraded,
            "canary_status": "disabled",
            "analysis_method": "none",
            "analysis_status": "not_applicable",
            "risk_score": None,
        }


class LittleCanaryPlugin(Star):
    def __init__(self, context: Context) -> None:
        super().__init__(context)
        self._screen = StructuralScreen()

    async def initialize(self) -> None:
        self.context.service.provide((ScreenService, self._screen))
        self.context.register_web_api(
            SCREEN_ROUTE,
            self.screen_page,
            ["POST"],
            "Screen selected text with Little Canary",
        )

    async def terminate(self) -> None:
        # AstrBot 4.30.4 leaves registered Web APIs in the context on unload.
        routes = self.context.registered_web_apis
        routes[:] = [api for api in routes if api[1] != self.screen_page]

    async def screen_page(self):
        username = request.username
        if not username:
            return error_response("Sign-in required", status_code=401)
        if username.startswith(API_KEY_USERNAME_PREFIX):
            return error_response("Dashboard session required", status_code=403)
        content_type = (request.content_type or "").split(";", 1)[0].strip().lower()
        if content_type != "application/json":
            return error_response("Expected JSON", status_code=415)
        try:
            length = int(request.headers.get("content-length", ""))
        except ValueError:
            return error_response("Content-Length required", status_code=411)
        if not 0 < length <= MAX_BODY_BYTES:
            return error_response("Body outside allowed size", status_code=413)
        raw = await request.body()
        if len(raw) > MAX_BODY_BYTES:
            return error_response("Body outside allowed size", status_code=413)
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError, RecursionError):
            payload = None
        text = (
            payload["text"]
            if isinstance(payload, dict) and payload.keys() == {"text"}
            else ""
        )
        return json_response(await self._screen.screen(text))
