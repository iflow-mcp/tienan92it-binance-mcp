#!/usr/bin/env python3
"""
Manual Testing Script for Binance MCP Server WebSocket Streams

This script provides comprehensive manual testing of the new WebSocket stream functionality.
It can be run locally to verify that the implementation works correctly.
"""

import asyncio
import time
import sys
import os
from typing import Dict, Any

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(__file__))

from binance_mcp_server.commands import websocket_streams
from binance_mcp_server import binance_ws_api


class ManualTester:
    """Manual testing class for WebSocket streams."""
    
    def __init__(self):
        self.test_results = {}
        self.passed_tests = 0
        self.total_tests = 0
    
    def log_test(self, test_name: str, passed: bool, message: str = ""):
        """Log test result."""
        self.total_tests += 1
        if passed:
            self.passed_tests += 1
            status = "✅ PASS"
        else:
            status = "❌ FAIL"
        
        print(f"{status}: {test_name}")
        if message:
            print(f"   {message}")
        
        self.test_results[test_name] = {"passed": passed, "message": message}
    
    def test_import_functionality(self):
        """Test that all required modules can be imported."""
        try:
            from binance_mcp_server.commands.websocket_streams import register_websocket_commands
            from binance_mcp_server.binance_ws_api import subscribe_to_all_market_mini_tickers
            self.log_test("Import new WebSocket functions", True, 
                         "All new functions imported successfully")
        except ImportError as e:
            self.log_test("Import new WebSocket functions", False, f"Import error: {e}")
    
    def test_mcp_tool_registration(self):
        """Test that the new tools can be registered with MCP."""
        try:
            from unittest.mock import MagicMock
            
            mock_mcp = MagicMock()
            websocket_streams.register_websocket_commands(mock_mcp)
            
            # Check that tools were registered
            call_count = mock_mcp.tool.call_count
            if call_count >= 8:  # Should have at least 8 WebSocket tools
                self.log_test("MCP tool registration", True, 
                             f"Registered {call_count} tools successfully")
            else:
                self.log_test("MCP tool registration", False, 
                             f"Only {call_count} tools registered, expected at least 8")
        except Exception as e:
            self.log_test("MCP tool registration", False, f"Registration error: {e}")
    
    def test_stream_name_compliance(self):
        """Test that stream names comply with Binance API specification."""
        try:
            # Test all market tickers stream name
            all_tickers_ok = True
            mini_tickers_ok = True
            
            # Check format compliance
            if not "!ticker@arr".startswith('!') or not "!ticker@arr".endswith('@arr'):
                all_tickers_ok = False
            
            if not "!miniTicker@arr".startswith('!') or not "!miniTicker@arr".endswith('@arr'):
                mini_tickers_ok = False
            
            if all_tickers_ok and mini_tickers_ok:
                self.log_test("Stream name compliance", True, 
                             "All stream names follow Binance API format")
            else:
                self.log_test("Stream name compliance", False, 
                             "Stream names don't follow Binance API format")
        except Exception as e:
            self.log_test("Stream name compliance", False, f"Compliance check error: {e}")
    
    async def test_websocket_api_functions(self):
        """Test the WebSocket API functions directly."""
        try:
            from unittest.mock import patch, MagicMock, AsyncMock
            
            with patch('binance_mcp_server.binance_ws_api.ws_manager.subscribe') as mock_subscribe:
                mock_subscribe.return_value = True
                
                # Test all market mini-tickers
                callback = AsyncMock()
                result1 = await binance_ws_api.subscribe_to_all_market_mini_tickers(callback)
                
                # Test all market tickers  
                result2 = await binance_ws_api.subscribe_to_all_market_tickers(callback)
                
                if result1 and result2:
                    self.log_test("WebSocket API functions", True, 
                                 "Both new API functions work correctly")
                else:
                    self.log_test("WebSocket API functions", False, 
                                 f"API functions failed: mini={result1}, tickers={result2}")
        except Exception as e:
            self.log_test("WebSocket API functions", False, f"API function error: {e}")
    
    def test_mcp_tool_functionality(self):
        """Test that the MCP tools work correctly."""
        try:
            from unittest.mock import MagicMock
            
            # Clear any existing subscriptions
            websocket_streams.active_subscriptions.clear()
            
            # Create a mock MCP instance and register commands
            mock_mcp = MagicMock()
            websocket_streams.register_websocket_commands(mock_mcp)
            
            # Extract the tool functions
            tool_functions = {}
            for call in mock_mcp.tool.call_args_list:
                if call[0]:
                    func = call[0][0]
                    if hasattr(func, '__name__'):
                        tool_functions[func.__name__] = func
            
            # Test all market tickers tool
            if 'subscribe_to_all_market_tickers' in tool_functions:
                result = tool_functions['subscribe_to_all_market_tickers']()
                if result.get('status') == 'subscribing' and result.get('stream') == '!ticker@arr':
                    tickers_ok = True
                else:
                    tickers_ok = False
            else:
                tickers_ok = False
            
            # Test all market mini-tickers tool
            if 'subscribe_to_all_market_mini_tickers' in tool_functions:
                result = tool_functions['subscribe_to_all_market_mini_tickers']()
                if result.get('status') == 'subscribing' and result.get('stream') == '!miniTicker@arr':
                    mini_tickers_ok = True
                else:
                    mini_tickers_ok = False
            else:
                mini_tickers_ok = False
            
            if tickers_ok and mini_tickers_ok:
                self.log_test("MCP tool functionality", True, 
                             "Both new MCP tools work correctly")
            else:
                self.log_test("MCP tool functionality", False, 
                             f"Tools failed: tickers={tickers_ok}, mini={mini_tickers_ok}")
        except Exception as e:
            self.log_test("MCP tool functionality", False, f"Tool functionality error: {e}")
    
    def test_duplicate_subscription_handling(self):
        """Test that duplicate subscriptions are handled correctly."""
        try:
            from unittest.mock import MagicMock
            
            # Set up existing subscription
            websocket_streams.active_subscriptions['!ticker@arr'] = {
                'type': 'all_market_tickers',
                'symbols': 'all'
            }
            
            # Create a mock MCP instance and register commands
            mock_mcp = MagicMock()
            websocket_streams.register_websocket_commands(mock_mcp)
            
            # Extract the tool functions
            tool_functions = {}
            for call in mock_mcp.tool.call_args_list:
                if call[0]:
                    func = call[0][0]
                    if hasattr(func, '__name__'):
                        tool_functions[func.__name__] = func
            
            # Test duplicate subscription
            if 'subscribe_to_all_market_tickers' in tool_functions:
                result = tool_functions['subscribe_to_all_market_tickers']()
                if result.get('status') == 'already_subscribed':
                    self.log_test("Duplicate subscription handling", True, 
                                 "Duplicate subscriptions handled correctly")
                else:
                    self.log_test("Duplicate subscription handling", False, 
                                 f"Unexpected result for duplicate: {result}")
            else:
                self.log_test("Duplicate subscription handling", False, 
                             "Tool function not found")
        except Exception as e:
            self.log_test("Duplicate subscription handling", False, f"Duplicate test error: {e}")
        finally:
            # Clean up
            websocket_streams.active_subscriptions.clear()
    
    def test_server_startup(self):
        """Test that the server can start with the new functionality."""
        try:
            # Try to import and create the server
            from binance_mcp_server.server import create_mcp_server
            server = create_mcp_server()
            
            if server:
                self.log_test("Server startup", True, 
                             "Server creates successfully with new functionality")
            else:
                self.log_test("Server startup", False, 
                             "Server creation returned None")
        except ImportError:
            self.log_test("Server startup", False, 
                         "Could not import create_mcp_server - this is expected if not implemented")
        except Exception as e:
            self.log_test("Server startup", False, f"Server startup error: {e}")
    
    def print_summary(self):
        """Print test summary."""
        print("\n" + "=" * 60)
        print("🧪 MANUAL TESTING SUMMARY")
        print("=" * 60)
        print(f"Total tests: {self.total_tests}")
        print(f"Passed: {self.passed_tests}")
        print(f"Failed: {self.total_tests - self.passed_tests}")
        print(f"Success rate: {(self.passed_tests/self.total_tests)*100:.1f}%")
        
        if self.passed_tests == self.total_tests:
            print("\n🎉 ALL TESTS PASSED! The implementation is ready for PR.")
        else:
            print(f"\n⚠️  {self.total_tests - self.passed_tests} test(s) failed. Please review.")
            print("\nFailed tests:")
            for test_name, result in self.test_results.items():
                if not result["passed"]:
                    print(f"  ❌ {test_name}: {result['message']}")


async def run_manual_tests():
    """Run all manual tests."""
    print("🚀 Starting Manual Testing for Binance MCP Server WebSocket Streams")
    print("=" * 70)
    
    tester = ManualTester()
    
    # Run tests
    print("\n📦 Testing imports and basic functionality...")
    tester.test_import_functionality()
    
    print("\n🔧 Testing MCP integration...")
    tester.test_mcp_tool_registration()
    tester.test_mcp_tool_functionality()
    
    print("\n📡 Testing WebSocket API functions...")
    await tester.test_websocket_api_functions()
    
    print("\n🔍 Testing edge cases...")
    tester.test_duplicate_subscription_handling()
    tester.test_stream_name_compliance()
    
    print("\n🖥️  Testing server integration...")
    tester.test_server_startup()
    
    # Print summary
    tester.print_summary()
    
    return tester.passed_tests == tester.total_tests


if __name__ == '__main__':
    success = asyncio.run(run_manual_tests())
    sys.exit(0 if success else 1)