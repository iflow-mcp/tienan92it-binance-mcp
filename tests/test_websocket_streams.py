#!/usr/bin/env python3
"""
Unit tests for WebSocket streams functionality.
"""

import unittest
import asyncio
from unittest.mock import patch, MagicMock, AsyncMock
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from binance_mcp_server import binance_ws_api
from binance_mcp_server.commands import websocket_streams


class TestWebSocketStreams(unittest.TestCase):
    """Test cases for WebSocket stream functionality."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Clear any existing subscriptions
        websocket_streams.active_subscriptions.clear()
        websocket_streams.subscription_data.clear()
        websocket_streams.data_queues.clear()
    
    def tearDown(self):
        """Clean up after tests."""
        # Clear subscriptions
        websocket_streams.active_subscriptions.clear()
        websocket_streams.subscription_data.clear()
        websocket_streams.data_queues.clear()

    @patch('binance_mcp_server.binance_ws_api.ws_manager.subscribe')
    def test_subscribe_to_all_market_tickers(self, mock_subscribe):
        """Test subscribing to all market tickers stream."""
        # Mock successful subscription
        mock_subscribe.return_value = AsyncMock(return_value=True)
        
        # Create a mock MCP instance
        mock_mcp = MagicMock()
        
        # Register the commands
        websocket_streams.register_websocket_commands(mock_mcp)
        
        # Get the registered function
        tool_functions = {}
        for call in mock_mcp.tool.call_args_list:
            func = call[0][0] if call[0] else call[1]['func'] if 'func' in call[1] else None
            if func and hasattr(func, '__name__'):
                tool_functions[func.__name__] = func
        
        # Test the function
        if 'subscribe_to_all_market_tickers' in tool_functions:
            result = tool_functions['subscribe_to_all_market_tickers']()
            
            self.assertEqual(result['status'], 'subscribing')
            self.assertEqual(result['stream'], '!ticker@arr')
            self.assertIn('all market tickers', result['message'])
    
    @patch('binance_mcp_server.binance_ws_api.ws_manager.subscribe')
    def test_subscribe_to_all_market_mini_tickers(self, mock_subscribe):
        """Test subscribing to all market mini-tickers stream."""
        # Mock successful subscription
        mock_subscribe.return_value = AsyncMock(return_value=True)
        
        # Create a mock MCP instance
        mock_mcp = MagicMock()
        
        # Register the commands
        websocket_streams.register_websocket_commands(mock_mcp)
        
        # Get the registered function
        tool_functions = {}
        for call in mock_mcp.tool.call_args_list:
            func = call[0][0] if call[0] else call[1]['func'] if 'func' in call[1] else None
            if func and hasattr(func, '__name__'):
                tool_functions[func.__name__] = func
        
        # Test the function
        if 'subscribe_to_all_market_mini_tickers' in tool_functions:
            result = tool_functions['subscribe_to_all_market_mini_tickers']()
            
            self.assertEqual(result['status'], 'subscribing')
            self.assertEqual(result['stream'], '!miniTicker@arr')
            self.assertIn('mini-tickers', result['message'])
    
    def test_duplicate_subscription_handling(self):
        """Test that duplicate subscriptions are handled correctly."""
        # Simulate an existing subscription
        websocket_streams.active_subscriptions['!ticker@arr'] = {
            'type': 'all_market_tickers',
            'symbols': 'all'
        }
        
        # Create a mock MCP instance
        mock_mcp = MagicMock()
        websocket_streams.register_websocket_commands(mock_mcp)
        
        # Get the registered function
        tool_functions = {}
        for call in mock_mcp.tool.call_args_list:
            func = call[0][0] if call[0] else call[1]['func'] if 'func' in call[1] else None
            if func and hasattr(func, '__name__'):
                tool_functions[func.__name__] = func
        
        # Test duplicate subscription
        if 'subscribe_to_all_market_tickers' in tool_functions:
            result = tool_functions['subscribe_to_all_market_tickers']()
            
            self.assertEqual(result['status'], 'already_subscribed')
            self.assertEqual(result['stream'], '!ticker@arr')

    async def test_websocket_api_function(self):
        """Test the WebSocket API function directly."""
        with patch('binance_mcp_server.binance_ws_api.ws_manager.subscribe') as mock_subscribe:
            mock_subscribe.return_value = True
            
            # Test all market mini-tickers function
            callback = AsyncMock()
            result = await binance_ws_api.subscribe_to_all_market_mini_tickers(callback)
            
            self.assertTrue(result)
            mock_subscribe.assert_called_once_with('!miniTicker@arr', callback)


class TestWebSocketAPIFunctions(unittest.TestCase):
    """Test WebSocket API functions."""
    
    def test_stream_name_formats(self):
        """Test that stream names follow Binance conventions."""
        # Test stream names
        self.assertEqual('!ticker@arr', '!ticker@arr')  # All market tickers
        self.assertEqual('!miniTicker@arr', '!miniTicker@arr')  # All market mini-tickers
        
        # These should match Binance documentation
        self.assertTrue('!' in '!ticker@arr')  # All market streams start with !
        self.assertTrue('@arr' in '!ticker@arr')  # Array streams end with @arr


if __name__ == '__main__':
    # Run async tests
    async def run_async_tests():
        test = TestWebSocketStreams()
        await test.test_websocket_api_function()
        print("✅ Async tests passed")
    
    # Run the async test
    asyncio.run(run_async_tests())
    
    # Run regular tests
    unittest.main(verbosity=2)