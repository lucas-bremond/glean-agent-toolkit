"""Tests for the Messages tool."""

from unittest.mock import MagicMock, patch

import httpx
import pytest

from glean.agent_toolkit.tools.messages import messages


class TestMessages:
    """Tests for the messages tool."""

    def test_messages_channel_success(self) -> None:
        """Test successful messages retrieval from a channel."""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "messages": [{"text": "Test message"}],
            "searchResponse": {
                "rewrittenFacetFilters": [
                    {"values": [{"relationType": "lt"}]}  # lowercase from API
                ]
            },
        }
        mock_response.raise_for_status = MagicMock()

        with patch("glean.agent_toolkit.tools.messages.httpx.Client") as mock_client_class:
            mock_client = MagicMock()
            mock_client.__enter__ = MagicMock(return_value=mock_client)
            mock_client.__exit__ = MagicMock(return_value=False)
            mock_client.post.return_value = mock_response
            mock_client_class.return_value = mock_client

            with patch.dict(
                "os.environ",
                {"GLEAN_API_TOKEN": "test-token", "GLEAN_INSTANCE": "test-instance"},
            ):
                result = messages(id_type="CHANNEL_NAME", id="general", datasource="SLACK")

            assert result is not None
            assert "result" in result
            assert result.get("error") is None
            assert result["result"]["messages"][0]["text"] == "Test message"
            # Verify lowercase enum values are preserved (not validated by SDK)
            assert (
                result["result"]["searchResponse"]["rewrittenFacetFilters"][0]["values"][0][
                    "relationType"
                ]
                == "lt"
            )

    def test_messages_thread_success(self) -> None:
        """Test successful messages retrieval from a thread."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"messages": [{"text": "Thread message"}]}
        mock_response.raise_for_status = MagicMock()

        with patch("glean.agent_toolkit.tools.messages.httpx.Client") as mock_client_class:
            mock_client = MagicMock()
            mock_client.__enter__ = MagicMock(return_value=mock_client)
            mock_client.__exit__ = MagicMock(return_value=False)
            mock_client.post.return_value = mock_response
            mock_client_class.return_value = mock_client

            with patch.dict(
                "os.environ",
                {"GLEAN_API_TOKEN": "test-token", "GLEAN_INSTANCE": "test-instance"},
            ):
                result = messages(
                    id_type="THREAD_ID",
                    id="C12345678.1234567890",
                    datasource="SLACK",
                    include_root_message=True,
                )

            assert result is not None
            assert "result" in result
            assert result.get("error") is None

    def test_messages_with_direction(self) -> None:
        """Test messages retrieval with direction parameter."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"messages": []}
        mock_response.raise_for_status = MagicMock()

        with patch("glean.agent_toolkit.tools.messages.httpx.Client") as mock_client_class:
            mock_client = MagicMock()
            mock_client.__enter__ = MagicMock(return_value=mock_client)
            mock_client.__exit__ = MagicMock(return_value=False)
            mock_client.post.return_value = mock_response
            mock_client_class.return_value = mock_client

            with patch.dict(
                "os.environ",
                {"GLEAN_API_TOKEN": "test-token", "GLEAN_INSTANCE": "test-instance"},
            ):
                result = messages(
                    id_type="CHANNEL_NAME",
                    id="general",
                    datasource="MICROSOFTTEAMS",
                    direction="NEWER",
                    timestamp_millis=1704067200000,
                )

            assert result is not None
            assert "result" in result
            # Verify the request was made with correct parameters
            call_args = mock_client.post.call_args
            assert call_args[1]["json"]["direction"] == "NEWER"
            assert call_args[1]["json"]["timestampMillis"] == 1704067200000

    def test_messages_api_error(self) -> None:
        """Test messages tool handling of API errors."""
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.text = "Bad Request: Invalid channel"
        mock_response.raise_for_status.side_effect = httpx.HTTPStatusError(
            "Bad Request", request=MagicMock(), response=mock_response
        )

        with patch("glean.agent_toolkit.tools.messages.httpx.Client") as mock_client_class:
            mock_client = MagicMock()
            mock_client.__enter__ = MagicMock(return_value=mock_client)
            mock_client.__exit__ = MagicMock(return_value=False)
            mock_client.post.return_value = mock_response
            mock_client_class.return_value = mock_client

            with patch.dict(
                "os.environ",
                {"GLEAN_API_TOKEN": "test-token", "GLEAN_INSTANCE": "test-instance"},
            ):
                result = messages(
                    id_type="CHANNEL_NAME", id="nonexistent-channel", datasource="SLACK"
                )

            assert result is not None
            assert "error" in result
            assert result["result"] is None
            assert "API error" in result["error"]

    def test_messages_missing_env_vars(self) -> None:
        """Test messages tool with missing environment variables."""
        with patch.dict("os.environ", {}, clear=True):
            result = messages(id_type="CHANNEL_NAME", id="general", datasource="SLACK")

        assert result is not None
        assert "error" in result
        assert result["result"] is None
        assert "GLEAN_API_TOKEN" in result["error"] or "GLEAN_INSTANCE" in result["error"]

    def test_messages_request_body_construction(self) -> None:
        """Test that the request body is constructed correctly."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"messages": []}
        mock_response.raise_for_status = MagicMock()

        with patch("glean.agent_toolkit.tools.messages.httpx.Client") as mock_client_class:
            mock_client = MagicMock()
            mock_client.__enter__ = MagicMock(return_value=mock_client)
            mock_client.__exit__ = MagicMock(return_value=False)
            mock_client.post.return_value = mock_response
            mock_client_class.return_value = mock_client

            with patch.dict(
                "os.environ",
                {"GLEAN_API_TOKEN": "test-token", "GLEAN_INSTANCE": "test-instance"},
            ):
                messages(
                    id_type="CONVERSATION_ID",
                    id="glean_15349475685754208208",
                    datasource="SLACK",
                    include_root_message=True,
                    direction="OLDER",
                    timestamp_millis=1704067200000,
                )

            # Verify request was made to correct URL
            call_args = mock_client.post.call_args
            assert call_args[0][0] == "https://test-instance-be.glean.com/rest/api/v1/messages"

            # Verify request body
            request_body = call_args[1]["json"]
            assert request_body["idType"] == "CONVERSATION_ID"
            assert request_body["id"] == "glean_15349475685754208208"
            assert request_body["datasource"] == "SLACK"
            assert request_body["includeRootMessage"] is True
            assert request_body["direction"] == "OLDER"
            assert request_body["timestampMillis"] == 1704067200000

            # Verify headers
            headers = call_args[1]["headers"]
            assert headers["Authorization"] == "Bearer test-token"
            assert headers["Content-Type"] == "application/json"
