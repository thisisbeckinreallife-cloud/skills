"""FastAPI app — webhook ManyChat → Claude → respuesta Dynamic Block v2."""

from __future__ import annotations

import hmac
import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.responses import JSONResponse

from app.config import Settings
from app.db.engine import Database, init_db
from app.db.migrations import migrate
from app.db import repo
from app.deps import (
    get_business,
    get_claude_client,
    get_db,
    get_rate_limiter,
    get_settings,
)
from app.prompts.system_prompt import build_system_blocks
from app.schemas.business import BusinessConfig
from app.schemas.manychat import (
    DynamicBlockContent,
    DynamicBlockOut,
    ManyChatWebhookIn,
    TextMessageOut,
)
from app.services import conversation, lead_state, marker_parser, prompt_builder
from app.services.claude_client import ClaudeClient
from app.services.manychat_formatter import build_response
from app.services.rate_limit import RateLimiter

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    logging.basicConfig(
        level=settings.log_level,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    db = init_db(settings.database_path)
    await migrate(db)
    logger.info("startup_complete db=%s model=%s", settings.database_path, settings.claude_model)
    yield


app = FastAPI(title="Setter/Closer IA — The Shift", lifespan=lifespan)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/webhook/manychat", response_model=DynamicBlockOut)
async def manychat_webhook(
    payload: ManyChatWebhookIn,
    x_webhook_secret: str = Header(..., alias="X-Webhook-Secret"),
    settings: Settings = Depends(get_settings),
    business: BusinessConfig = Depends(get_business),
    db: Database = Depends(get_db),
    claude: ClaudeClient = Depends(get_claude_client),
    limiter: RateLimiter = Depends(get_rate_limiter),
) -> DynamicBlockOut:
    if not hmac.compare_digest(x_webhook_secret, settings.webhook_secret):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid webhook secret")

    if not limiter.check(payload.subscriber_id):
        logger.warning("rate_limited subscriber=%s", _redact(payload.subscriber_id))
        return DynamicBlockOut(
            content=DynamicBlockContent(
                messages=[TextMessageOut(text="Voy un poco saturado, dame unos segundos y vuelve a escribirme.")],
                actions=[],
            )
        )

    user_text = payload.last_input_text.strip()
    if not user_text:
        return DynamicBlockOut(
            content=DynamicBlockContent(
                messages=[TextMessageOut(text="No te llegó texto. ¿Me cuentas en un mensaje qué necesitas?")],
                actions=[],
            )
        )

    async with db.connect() as conn:
        lead = await repo.upsert_lead(conn, payload.model_dump())
        context = await conversation.load_context(
            conn, lead.id, max_recent=business.conversation.max_turns_verbatim
        )

    system_blocks = build_system_blocks(business, settings.brief_path)
    messages = prompt_builder.build_user_messages(lead, context, user_text)

    raw_text = await claude.call(system_blocks, messages)
    parsed = marker_parser.parse(raw_text)

    async with db.connect() as conn:
        actions = await lead_state.apply_actions(conn, lead, parsed)
        await lead_state.finalize_timestamp_marks(conn, lead.id)
        await conversation.save_turn(conn, lead.id, user_text, parsed.user_visible_text)

    await conversation.maybe_schedule_summarize(
        db, lead.id, threshold=business.conversation.summarize_threshold,
        summarizer=claude.summarize,
    )

    return build_response(
        parsed.user_visible_text,
        actions,
        max_chunks=business.whatsapp.max_chunks_per_response,
        max_chars=business.whatsapp.message_chunk_max_chars,
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


def _redact(value: str | None) -> str:
    if not value:
        return ""
    return f"***{value[-4:]}" if len(value) >= 4 else "***"
