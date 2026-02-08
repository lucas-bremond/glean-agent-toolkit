"""Messages tool for retrieving messages from chat platforms."""

from __future__ import annotations

from typing import Annotated, Literal, TypedDict

from pydantic import Field

import glean.agent_toolkit.tools._common as common
from glean.agent_toolkit.decorators import tool_spec
from glean.api_client import models


class MessagesSuccess(TypedDict):
    """Successful messages result payload."""

    result: models.MessagesResponse


class MessagesError(TypedDict):
    """Error result payload for messages."""

    error: str
    result: None


@tool_spec(
    name="messages",
    description=(
        "Retrieves messages from messaging and chat platforms like Slack and Microsoft Teams.\n"
        "INSTRUCTIONS:\n"
        "- Use this tool to retrieve messages from a specific channel, thread, or conversation.\n"
        "- You must provide the id_type and id to identify the source.\n"
        "- For channel messages, use id_type='CHANNEL_NAME' with the channel name.\n"
        "- For thread messages, use id_type='THREAD_ID' with the thread ID.\n"
        "- For conversation messages, use id_type='CONVERSATION_ID' with the document ID."
    ),
)
def messages(
    id_type: Annotated[
        Literal["CHANNEL_NAME", "THREAD_ID", "CONVERSATION_ID"],
        Field(
            description=(
                "Type of the id in the request. "
                "CHANNEL_NAME for channel, THREAD_ID for thread, "
                "CONVERSATION_ID for conversation."
            ),
            examples=["CHANNEL_NAME", "THREAD_ID", "CONVERSATION_ID"],
        ),
    ],
    id: Annotated[
        str,
        Field(
            description=(
                "ID corresponding to the requested id_type. "
                "For channels and threads, use the datasource's ID. "
                "For conversations, use the document's ID."
            ),
            examples=["general", "C12345678", "glean_15349475685754208208"],
        ),
    ],
    datasource: Annotated[
        Literal["SLACK", "MICROSOFTTEAMS"] | None,
        Field(
            description=("The type of the data source. Defaults to SLACK if not specified."),
            examples=["SLACK", "MICROSOFTTEAMS"],
        ),
    ] = None,
    include_root_message: Annotated[
        bool | None,
        Field(
            description="Whether to include the root message in the response.",
        ),
    ] = None,
    direction: Annotated[
        Literal["OLDER", "NEWER"] | None,
        Field(
            description=(
                "The direction of results relative to the reference timestamp. "
                "Defaults to OLDER. Only applicable when using a message_id."
            ),
        ),
    ] = None,
    timestamp_millis: Annotated[
        int | None,
        Field(
            description=(
                "Timestamp in milliseconds of the reference message. "
                "Only applicable when using a message_id."
            ),
        ),
    ] = None,
) -> MessagesSuccess | MessagesError:
    """Retrieve messages from chat platforms.

    Args:
        id_type (Literal["CHANNEL_NAME", "THREAD_ID", "CONVERSATION_ID"]): The type of ID.
        id (str): The ID corresponding to the id_type.
        datasource (Literal["SLACK", "MICROSOFTTEAMS"] | None, optional): The data source type.
            Defaults to None (SLACK).
        include_root_message (bool | None, optional): Whether to include root message.
            Defaults to None.
        direction (Literal["OLDER", "NEWER"] | None, optional): The direction of results.
            Defaults to None (OLDER).
        timestamp_millis (int | None, optional): The reference timestamp in milliseconds.
            Defaults to None.

    Returns:
        MessagesSuccess | MessagesError: The result containing messages or an error.
    """
    try:
        with common.api_client() as g_client:
            # Map string literals to enum values
            id_type_enum = models.IDType(id_type)
            datasource_enum = models.Datasource(datasource) if datasource else None
            direction_enum = models.Direction(direction) if direction else None

            result = g_client.client.messages.retrieve(
                id_type=id_type_enum,
                id=id,
                datasource=datasource_enum,
                include_root_message=include_root_message,
                direction=direction_enum,
                timestamp_millis=timestamp_millis,
            )

        return {"result": result}
    except Exception as e:
        return {"error": str(e), "result": None}
