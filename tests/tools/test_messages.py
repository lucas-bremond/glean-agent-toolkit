"""Tests for the Messages tool."""

from unittest.mock import MagicMock, patch

from glean.agent_toolkit.tools.messages import messages
from glean.api_client import models


class TestMessages:
    """Tests for the messages tool."""

    def test_messages_channel_success(self) -> None:
        """Test successful messages retrieval from a channel."""
        mock_response = MagicMock()
        mock_response.messages = [{"text": "Test message"}]

        with patch("glean.agent_toolkit.tools._common.api_client") as mock_api_client:
            mock_client = MagicMock()
            mock_client.client.messages.retrieve.return_value = mock_response
            mock_api_client.return_value.__enter__.return_value = mock_client

            result = messages(id_type="CHANNEL_NAME", id="general")

            assert result is not None
            assert "result" in result
            assert result.get("error") is None
            assert result["result"] == mock_response

            mock_client.client.messages.retrieve.assert_called_once_with(
                id_type=models.IDType.CHANNEL_NAME,
                id="general",
                datasource=None,
                include_root_message=None,
                direction=None,
                timestamp_millis=None,
            )

    def test_messages_thread_success(self) -> None:
        """Test successful messages retrieval from a thread."""
        mock_response = MagicMock()

        with patch("glean.agent_toolkit.tools._common.api_client") as mock_api_client:
            mock_client = MagicMock()
            mock_client.client.messages.retrieve.return_value = mock_response
            mock_api_client.return_value.__enter__.return_value = mock_client

            result = messages(id_type="THREAD_ID", id="C12345678.1234567890")

            assert result is not None
            assert "result" in result
            assert result.get("error") is None

            mock_client.client.messages.retrieve.assert_called_once_with(
                id_type=models.IDType.THREAD_ID,
                id="C12345678.1234567890",
                datasource=None,
                include_root_message=None,
                direction=None,
                timestamp_millis=None,
            )

    def test_messages_with_datasource(self) -> None:
        """Test messages retrieval with explicit datasource."""
        mock_response = MagicMock()

        with patch("glean.agent_toolkit.tools._common.api_client") as mock_api_client:
            mock_client = MagicMock()
            mock_client.client.messages.retrieve.return_value = mock_response
            mock_api_client.return_value.__enter__.return_value = mock_client

            result = messages(
                id_type="CHANNEL_NAME",
                id="engineering",
                datasource="MICROSOFTTEAMS",
            )

            assert result is not None
            assert "result" in result
            assert result.get("error") is None

            mock_client.client.messages.retrieve.assert_called_once_with(
                id_type=models.IDType.CHANNEL_NAME,
                id="engineering",
                datasource=models.Datasource.MICROSOFTTEAMS,
                include_root_message=None,
                direction=None,
                timestamp_millis=None,
            )

    def test_messages_with_all_options(self) -> None:
        """Test messages retrieval with all optional parameters."""
        mock_response = MagicMock()

        with patch("glean.agent_toolkit.tools._common.api_client") as mock_api_client:
            mock_client = MagicMock()
            mock_client.client.messages.retrieve.return_value = mock_response
            mock_api_client.return_value.__enter__.return_value = mock_client

            result = messages(
                id_type="CONVERSATION_ID",
                id="glean_123456789",
                datasource="SLACK",
                include_root_message=True,
                direction="NEWER",
                timestamp_millis=1704067200000,
            )

            assert result is not None
            assert "result" in result
            assert result.get("error") is None

            mock_client.client.messages.retrieve.assert_called_once_with(
                id_type=models.IDType.CONVERSATION_ID,
                id="glean_123456789",
                datasource=models.Datasource.SLACK,
                include_root_message=True,
                direction=models.Direction.NEWER,
                timestamp_millis=1704067200000,
            )

    def test_messages_api_error(self) -> None:
        """Test messages tool with API error response."""
        with patch("glean.agent_toolkit.tools._common.api_client") as mock_api_client:
            mock_client = MagicMock()
            mock_client.client.messages.retrieve.side_effect = Exception("API Error")
            mock_api_client.return_value.__enter__.return_value = mock_client

            result = messages(id_type="CHANNEL_NAME", id="general")

            assert result is not None
            assert "error" in result
            assert result["result"] is None
            assert "API Error" in result["error"]
