import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from app.llm_client import call_llm


@pytest.mark.asyncio
async def test_call_llm_returns_mocked_content():
    """Test that call_llm returns the mocked content string correctly."""
    mock_content = "This is the mocked response from OpenAI"
    mock_system = "You are a helpful assistant."
    mock_user = "What is the meaning of life?"
    
    with patch("app.llm_client.openai.AsyncOpenAI") as mock_client_class:
        # Create mock client
        mock_client = AsyncMock()
        mock_client_class.return_value = mock_client
        
        # Create a proper mock response structure
        # response.choices[0].message.content = mock_content
        mock_message = MagicMock()
        mock_message.content = mock_content
        
        mock_choice = MagicMock()
        mock_choice.message = mock_message
        
        mock_response = MagicMock()
        mock_response.choices = [mock_choice]
        
        # Make the async method return our mock response
        mock_client.chat.completions.create = AsyncMock(return_value=mock_response)
        
        # Call the function with both required arguments
        result = await call_llm(mock_user, mock_system)
        
        # Assert the result matches the mocked content
        assert result == mock_content
        
        # Verify the client was instantiated with API key
        mock_client_class.assert_called_once()
        
        # Verify the create method was called with correct messages
        mock_client.chat.completions.create.assert_called_once()
        call_args = mock_client.chat.completions.create.call_args
        assert call_args.kwargs["messages"][0]["content"] == mock_system
        assert call_args.kwargs["messages"][1]["content"] == mock_user
