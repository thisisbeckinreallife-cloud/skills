from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ManyChatWebhookIn(BaseModel):
    """Payload que ManyChat envía a /webhook/manychat vía External Request.

    Los campos custom_fields y tags vienen de ManyChat; se mapean dinámicamente
    en la configuración del bloque External Request.
    """

    model_config = ConfigDict(extra="allow")

    subscriber_id: str = Field(..., description="ID único del subscriber en ManyChat")
    first_name: str | None = None
    last_name: str | None = None
    whatsapp_phone: str | None = None
    last_input_text: str = Field(..., description="Último mensaje del usuario")

    funnel_stage: str | None = None
    coupon_status: str | None = None
    product_interest: str | None = None
    country: str | None = None
    profile_axis: str | None = None
    custom_facts: str | None = None

    tags: list[str] = Field(default_factory=list)
    entry_channel: str | None = "whatsapp"
    entry_origin: str | None = None


class ManyChatAction(BaseModel):
    """Acción ejecutable por ManyChat tras la respuesta.

    Formato Dynamic Block v2: https://manychat.com/help/integrations/dynamic-blocks
    """

    action: Literal["set_field_value", "add_tag", "remove_tag"]
    field_name: str | None = None
    value: Any | None = None
    tag_name: str | None = None


class TextMessageOut(BaseModel):
    type: Literal["text"] = "text"
    text: str


class DynamicBlockContent(BaseModel):
    messages: list[TextMessageOut]
    actions: list[ManyChatAction] = Field(default_factory=list)


class DynamicBlockOut(BaseModel):
    """Respuesta en formato Dynamic Block v2 que ManyChat espera."""

    version: Literal["v2"] = "v2"
    content: DynamicBlockContent
