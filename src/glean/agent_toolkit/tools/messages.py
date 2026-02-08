"""Messages tool for retrieving messages from chat platforms."""

from __future__ import annotations

import os
from typing import Annotated, Any, Literal, TypedDict

import httpx
from pydantic import Field

from glean.agent_toolkit.decorators import tool_spec


class MessagesSuccess(TypedDict):
    """Successful messages result payload."""

    result: dict[str, Any]


class MessagesError(TypedDict):
    """Error result payload for messages."""

    error: str
    result: None


def _make_messages_request(
    id_type: str,
    id: str,
    datasource: str,
    include_root_message: bool | None = None,
    direction: str | None = None,
    timestamp_millis: int | None = None,
) -> dict[str, Any]:
    """Make a direct HTTP request to the Glean Messages API.

    This bypasses the SDK's strict Pydantic model validation which fails when
    the API returns lowercase enum values (e.g., 'lt' instead of 'LT').

    Args:
        id_type (str): The type of ID (CHANNEL_NAME, THREAD_ID, CONVERSATION_ID).
        id (str): The ID corresponding to the id_type.
        datasource (str): The data source type (SLACK, MICROSOFTTEAMS, etc.).
        include_root_message (bool | None, optional): Whether to include the root message.
            Defaults to None.
        direction (str | None, optional): The direction of results (OLDER, NEWER).
            Defaults to None.
        timestamp_millis (int | None, optional): The reference timestamp in milliseconds.
            Defaults to None.

    Returns:
        dict[str, Any]: The raw API response as a dictionary.

    Raises:
        ValueError: If required environment variables are not set.
        httpx.HTTPStatusError: If the API returns an error status code.
    """
    instance = os.getenv("GLEAN_INSTANCE")
    api_token = os.getenv("GLEAN_API_TOKEN")

    if not api_token or not instance:
        raise ValueError("GLEAN_API_TOKEN and GLEAN_INSTANCE environment variables are required")

    url = f"https://{instance}-be.glean.com/rest/api/v1/messages"

    # Build request body
    body: dict[str, Any] = {
        "idType": id_type,
        "id": id,
        "datasource": datasource,
    }

    if include_root_message is not None:
        body["includeRootMessage"] = include_root_message

    if direction is not None:
        body["direction"] = direction

    if timestamp_millis is not None:
        body["timestampMillis"] = timestamp_millis

    headers = {
        "Authorization": f"Bearer {api_token}",
        "Content-Type": "application/json",
    }

    with httpx.Client() as client:
        response = client.post(url, json=body, headers=headers)
        response.raise_for_status()
        return response.json()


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
        Literal["SLACK", "SLACKENTGRID", "MICROSOFTTEAMS", "GCHAT", "FACEBOOKWORKPLACE"],
        Field(
            description="The type of the data source.",
            examples=["SLACK", "MICROSOFTTEAMS"],
        ),
    ],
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

    This tool uses direct HTTP requests to bypass the SDK's strict Pydantic
    model validation, which fails when the API returns lowercase enum values.

    Args:
        id_type (Literal["CHANNEL_NAME", "THREAD_ID", "CONVERSATION_ID"]): The type of ID.
        id (str): The ID corresponding to the id_type.
        datasource (str): The type of data source (SLACK, SLACKENTGRID, MICROSOFTTEAMS, etc.).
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
        result = _make_messages_request(
            id_type=id_type,
            id=id,
            datasource=datasource,
            include_root_message=include_root_message,
            direction=direction,
            timestamp_millis=timestamp_millis,
        )
        return {"result": result}
    except httpx.HTTPStatusError as e:
        error_body = e.response.text
        return {"error": f"API error ({e.response.status_code}): {error_body}", "result": None}
    except Exception as e:
        return {"error": str(e), "result": None}
