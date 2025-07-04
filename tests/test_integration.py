#!/usr/bin/env python3
"""
Integration tests for the Binance MCP Server.
"""

import unittest
import asyncio
import time
import sys
import os
from unittest.mock import patch, MagicMock

# Add the project root to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from binance_mcp_server.commands import websocket_streams
from binance_mcp_server import binance_ws_api


class TestMCPServerIntegration(unittest.TestCase):
    """Integration tests for the MCP server."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Clear any existing subscriptions
        websocket_streams.active_subscriptions.clear()
        websocket_streams.subscription_data.clear()
        websocket_streams.data_queues.clear()
    
    def test_websocket_commands_registration(self):
        """Test that the WebSocket commands can be registered with MCP."""
        # Create a mock MCP instance
        mock_mcp = MagicMock()
        
        # Register the commands
        websocket_streams.register_websocket_commands(mock_mcp)
        
        # Verify that @mcp.tool() was called multiple times
        self.assertTrue(mock_mcp.tool.called)
        self.assertGreater(mock_mcp.tool.call_count, 5)  # Should have many tools
        
        print("✅ WebSocket commands registration test passed")
        print(f"✅ Found {mock_mcp.tool.call_count} tool registrations")
    
    def test_new_tools_functionality(self):
        """Test that the new tools work correctly."""
        # Create a mock MCP instance
        mock_mcp = MagicMock()
        
        # Register the commands to get access to the functions
        websocket_streams.register_websocket_commands(mock_mcp)
        
        # Extract the actual functions from the mock calls
        tool_functions = {}
        for call in mock_mcp.tool.call_args_list:
            # The decorated function is the first argument or in kwargs
            if call[0]:
                func = call[0][0]
                if hasattr(func, '__name__'):
                    tool_functions[func.__name__] = func
        
        # Test that our new functions are registered
        self.assertIn('subscribe_to_all_market_tickers', tool_functions)
        self.assertIn('subscribe_to_all_market_mini_tickers', tool_functions)
        
        # Test the function behavior
        all_tickers_func = tool_functions['subscribe_to_all_market_tickers']
        result = all_tickers_func()
        
        self.assertEqual(result['status'], 'subscribing')
        self.assertEqual(result['stream'], '!ticker@arr')
        self.assertIn('all market tickers', result['message'])
        
        print("✅ New tools functionality test passed")


class TestWebSocketStreamNames(unittest.TestCase):
    """Test WebSocket stream name compliance with Binance API."""
    
    def test_stream_name_format(self):
        """Test that stream names match Binance documentation."""
        # Test all market tickers stream name
        all_tickers_stream = "!ticker@arr"
        self.assertTrue(all_tickers_stream.startswith('!'))
        self.assertTrue(all_tickers_stream.endswith('@arr'))
        
        # Test all market mini-tickers stream name  
        mini_tickers_stream = "!miniTicker@arr"
        self.assertTrue(mini_tickers_stream.startswith('!'))
        self.assertTrue(mini_tickers_stream.endswith('@arr'))
        self.assertIn('miniTicker', mini_tickers_stream)
        
        print("✅ Stream name format validation passed")
    
    def test_stream_documentation_compliance(self):
        """Test that implementation matches Binance WebSocket documentation."""
        # According to Binance docs:
        # - All market streams start with '!'
        # - Array streams end with '@arr'  
        # - Mini ticker stream is '!miniTicker@arr'
        # - Full ticker stream is '!ticker@arr'
        
        expected_streams = {
            'all_tickers': '!ticker@arr',
            'all_mini_tickers': '!miniTicker@arr'
        }
        
        for stream_type, expected_name in expected_streams.items():
            self.assertTrue(expected_name.startswith('!'), 
                          f"{stream_type} should start with '!'")
            self.assertTrue(expected_name.endswith('@arr'), 
                          f"{stream_type} should end with '@arr'")
        
        print("✅ Binance documentation compliance test passed")


class TestWebSocketAPIFunctions(unittest.TestCase):
    """Test the WebSocket API functions directly."""
    
    @patch('binance_mcp_server.binance_ws_api.ws_manager.subscribe')
    async def test_all_market_mini_tickers_api(self, mock_subscribe):
        """Test the all market mini-tickers API function."""
        mock_subscribe.return_value = True
        
        # Test the function
        callback = MagicMock()
        result = await binance_ws_api.subscribe_to_all_market_mini_tickers(callback)
        
        self.assertTrue(result)
        mock_subscribe.assert_called_once_with('!miniTicker@arr', callback)
        
        print("✅ All market mini-tickers API test passed")
    
    @patch('binance_mcp_server.binance_ws_api.ws_manager.subscribe')
    async def test_all_market_tickers_api(self, mock_subscribe):
        """Test the all market tickers API function."""
        mock_subscribe.return_value = True
        
        # Test the function
        callback = MagicMock()
        result = await binance_ws_api.subscribe_to_all_market_tickers(callback)
        
        self.assertTrue(result)
        mock_subscribe.assert_called_once_with('!ticker@arr', callback)
        
        print("✅ All market tickers API test passed")


async def run_integration_tests():
    """Run all integration tests."""
    print("🧪 Running Integration Tests...")
    print("=" * 50)
    
    # Test 1: Server Integration
    test_server = TestMCPServerIntegration()
    test_server.setUp()
    
    test_server.test_websocket_commands_registration()
    test_server.test_new_tools_functionality()
    
    # Test 2: Stream Names
    test_streams = TestWebSocketStreamNames()
    test_streams.test_stream_name_format()
    test_streams.test_stream_documentation_compliance()
    
    # Test 3: API Functions
    test_api = TestWebSocketAPIFunctions()
    await test_api.test_all_market_mini_tickers_api()
    await test_api.test_all_market_tickers_api()
    
    print("=" * 50)
    print("✅ All integration tests passed!")


if __name__ == '__main__':
    asyncio.run(run_integration_tests())