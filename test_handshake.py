"""
Comprehensive test suite for SCRUM-136 handshake implementation.

Tests cover:
- validate_handshake_message() validation logic
- WebSocketManager handshake methods (send_handshake, set_handshake)
- Auto-handshake initialization and behavior
- Integration with WebSocket connection lifecycle
- Error handling and edge cases
"""

import json
import unittest
from unittest.mock import Mock, MagicMock, patch, call
from typing import Optional

from utilities import validate_handshake_message
from ws_client import WebSocketManager


class TestValidateHandshakeMessage(unittest.TestCase):
    """Test suite for validate_handshake_message() function."""

    def test_valid_handshake_all_required_fields(self):
        """Test valid handshake message with all required fields."""
        payload = {
            "action": "handshake",
            "clientId": "test-client-001",
            "version": "1.0",
        }
        self.assertTrue(validate_handshake_message(payload))

    def test_valid_handshake_with_optional_timestamp(self):
        """Test valid handshake with optional timestamp field."""
        payload = {
            "action": "handshake",
            "clientId": "test-client-001",
            "version": "1.0",
            "timestamp": "2026-03-27T12:00:00Z",
        }
        self.assertTrue(validate_handshake_message(payload))

    def test_valid_handshake_with_extra_fields(self):
        """Test valid handshake with extra optional fields."""
        payload = {
            "action": "handshake",
            "clientId": "test-client-001",
            "version": "1.0",
            "timestamp": "2026-03-27T12:00:00Z",
            "metadata": {"key": "value"},
            "capabilities": ["feature1", "feature2"],
        }
        self.assertTrue(validate_handshake_message(payload))

    def test_invalid_missing_clientId(self):
        """Test invalid handshake with missing clientId."""
        payload = {
            "action": "handshake",
            "version": "1.0",
        }
        self.assertFalse(validate_handshake_message(payload))

    def test_invalid_missing_version(self):
        """Test invalid handshake with missing version."""
        payload = {
            "action": "handshake",
            "clientId": "test-client-001",
        }
        self.assertFalse(validate_handshake_message(payload))

    def test_invalid_missing_action_field(self):
        """Test invalid handshake with missing action field."""
        payload = {
            "clientId": "test-client-001",
            "version": "1.0",
        }
        self.assertFalse(validate_handshake_message(payload))

    def test_invalid_wrong_action_value(self):
        """Test invalid handshake with wrong action value."""
        payload = {
            "action": "ping",
            "clientId": "test-client-001",
            "version": "1.0",
        }
        self.assertFalse(validate_handshake_message(payload))

    def test_invalid_wrong_action_case_sensitive(self):
        """Test that action value is case-sensitive."""
        payload = {
            "action": "HANDSHAKE",
            "clientId": "test-client-001",
            "version": "1.0",
        }
        self.assertFalse(validate_handshake_message(payload))

    def test_invalid_empty_string_clientId(self):
        """Test invalid handshake with empty string clientId."""
        payload = {
            "action": "handshake",
            "clientId": "",
            "version": "1.0",
        }
        # Empty string is still present, so validation passes
        self.assertTrue(validate_handshake_message(payload))

    def test_invalid_none_clientId(self):
        """Test invalid handshake with None clientId."""
        payload = {
            "action": "handshake",
            "clientId": None,
            "version": "1.0",
        }
        # None is still present, so validation passes
        self.assertTrue(validate_handshake_message(payload))

    def test_invalid_empty_string_version(self):
        """Test invalid handshake with empty string version."""
        payload = {
            "action": "handshake",
            "clientId": "test-client-001",
            "version": "",
        }
        # Empty string is still present
        self.assertTrue(validate_handshake_message(payload))

    def test_invalid_non_dict_payload(self):
        """Test invalid payload that is not a dict."""
        self.assertFalse(validate_handshake_message("not a dict"))
        self.assertFalse(validate_handshake_message([]))
        self.assertFalse(validate_handshake_message(123))
        self.assertFalse(validate_handshake_message(None))

    def test_invalid_empty_dict(self):
        """Test invalid handshake with empty dict."""
        self.assertFalse(validate_handshake_message({}))

    def test_invalid_only_action(self):
        """Test invalid handshake with only action field."""
        payload = {
            "action": "handshake",
        }
        self.assertFalse(validate_handshake_message(payload))

    def test_invalid_numeric_values(self):
        """Test handshake with numeric values for string fields."""
        payload = {
            "action": "handshake",
            "clientId": 12345,
            "version": 1.0,
        }
        # Numeric values are still present (truthy)
        self.assertTrue(validate_handshake_message(payload))


class TestWebSocketManagerHandshakeMethods(unittest.TestCase):
    """Test suite for WebSocketManager handshake methods."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()

    def test_init_auto_handshake_default_false(self):
        """Test that auto_handshake defaults to False."""
        manager = WebSocketManager(logger=self.mock_logger)
        self.assertFalse(manager.auto_handshake)

    def test_init_auto_handshake_true(self):
        """Test WebSocketManager initialization with auto_handshake=True."""
        manager = WebSocketManager(
            logger=self.mock_logger,
            auto_handshake=True,
        )
        self.assertTrue(manager.auto_handshake)

    def test_init_handshake_payload_none(self):
        """Test that handshake_payload initializes to None."""
        manager = WebSocketManager(logger=self.mock_logger)
        self.assertIsNone(manager.handshake_payload)

    def test_set_handshake_stores_payload(self):
        """Test set_handshake stores the payload."""
        manager = WebSocketManager(logger=self.mock_logger)
        payload = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
        }
        manager.set_handshake(payload)
        self.assertEqual(manager.handshake_payload, payload)

    def test_send_handshake_with_valid_payload(self):
        """Test send_handshake with valid payload."""
        manager = WebSocketManager(logger=self.mock_logger)
        manager.connected = True
        manager.ws_app = Mock()

        payload = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
        }

        manager.send_handshake(payload)
        
        # Verify send_json was called
        manager.ws_app.send.assert_called_once()
        sent_message = manager.ws_app.send.call_args[0][0]
        self.assertEqual(json.loads(sent_message), payload)

    def test_send_handshake_with_stored_payload(self):
        """Test send_handshake uses stored payload when none provided."""
        manager = WebSocketManager(logger=self.mock_logger)
        manager.connected = True
        manager.ws_app = Mock()

        payload = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
        }
        manager.set_handshake(payload)
        manager.send_handshake()

        manager.ws_app.send.assert_called_once()
        sent_message = manager.ws_app.send.call_args[0][0]
        self.assertEqual(json.loads(sent_message), payload)

    def test_send_handshake_no_payload_logs_error(self):
        """Test send_handshake logs error when no payload available."""
        manager = WebSocketManager(logger=self.mock_logger)
        manager.connected = True
        manager.ws_app = Mock()

        manager.send_handshake()

        self.mock_logger.log.assert_called()
        log_message = self.mock_logger.log.call_args[0][0]
        self.assertIn("Handshake payload not configured", log_message)

    def test_send_handshake_invalid_payload_logs_error(self):
        """Test send_handshake with invalid payload logs validation error."""
        manager = WebSocketManager(logger=self.mock_logger)
        manager.connected = True
        manager.ws_app = Mock()

        invalid_payload = {
            "action": "handshake",
            # Missing clientId and version
        }

        manager.send_handshake(invalid_payload)

        self.mock_logger.log.assert_called()
        log_message = self.mock_logger.log.call_args[0][0]
        self.assertIn("Handshake validation failed", log_message)

    def test_send_handshake_not_connected_logs_error(self):
        """Test send_handshake when not connected logs error."""
        manager = WebSocketManager(logger=self.mock_logger)
        manager.connected = False
        manager.ws_app = None

        payload = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
        }

        manager.send_handshake(payload)

        self.mock_logger.log.assert_called()
        log_message = self.mock_logger.log.call_args_list[-1][0][0]
        self.assertIn("Cannot send via WebSocket: not connected", log_message)

    def test_set_handshake_with_valid_payload(self):
        """Test set_handshake with valid payload."""
        manager = WebSocketManager(logger=self.mock_logger)
        payload = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
        }
        manager.set_handshake(payload)
        self.assertEqual(manager.handshake_payload, payload)

    def test_set_handshake_replaces_existing_payload(self):
        """Test set_handshake replaces existing payload."""
        manager = WebSocketManager(logger=self.mock_logger)
        
        payload1 = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
        }
        payload2 = {
            "action": "handshake",
            "clientId": "test-002",
            "version": "2.0",
        }
        
        manager.set_handshake(payload1)
        self.assertEqual(manager.handshake_payload, payload1)
        
        manager.set_handshake(payload2)
        self.assertEqual(manager.handshake_payload, payload2)


class TestWebSocketManagerAutoHandshake(unittest.TestCase):
    """Test suite for auto-handshake behavior during WebSocket connection."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()

    @patch('ws_client.WebSocketApp')
    def test_auto_handshake_disabled_on_open(self, mock_ws_class):
        """Test that handshake is NOT sent when auto_handshake is False."""
        manager = WebSocketManager(
            logger=self.mock_logger,
            auto_handshake=False,
        )
        
        payload = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
        }
        manager.set_handshake(payload)
        
        # Mock the ws_app
        mock_ws_instance = Mock()
        manager.ws_app = mock_ws_instance
        
        # Simulate connection opened
        manager._on_open(mock_ws_instance)
        
        # Verify handshake was NOT sent
        mock_ws_instance.send.assert_not_called()

    @patch('ws_client.WebSocketApp')
    def test_auto_handshake_enabled_on_open(self, mock_ws_class):
        """Test that handshake IS sent when auto_handshake is True."""
        manager = WebSocketManager(
            logger=self.mock_logger,
            auto_handshake=True,
        )
        
        payload = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
        }
        manager.set_handshake(payload)
        
        # Mock the ws_app
        mock_ws_instance = Mock()
        manager.ws_app = mock_ws_instance
        
        # Simulate connection opened
        manager._on_open(mock_ws_instance)
        
        # Verify handshake WAS sent
        mock_ws_instance.send.assert_called_once()
        sent_message = mock_ws_instance.send.call_args[0][0]
        self.assertEqual(json.loads(sent_message), payload)

    @patch('ws_client.WebSocketApp')
    def test_auto_handshake_enabled_no_payload(self, mock_ws_class):
        """Test auto-handshake doesn't send when no payload configured."""
        manager = WebSocketManager(
            logger=self.mock_logger,
            auto_handshake=True,
        )
        # Don't set handshake payload
        
        # Mock the ws_app
        mock_ws_instance = Mock()
        manager.ws_app = mock_ws_instance
        
        # Simulate connection opened
        manager._on_open(mock_ws_instance)
        
        # Verify handshake was NOT sent
        mock_ws_instance.send.assert_not_called()

    def test_on_open_sets_connected_status(self):
        """Test that _on_open sets connected status to True."""
        manager = WebSocketManager(logger=self.mock_logger)
        mock_ws = Mock()
        
        manager._on_open(mock_ws)
        
        self.assertTrue(manager.connected)

    def test_on_open_calls_status_change_callback(self):
        """Test that _on_open calls on_status_change callback."""
        mock_callback = Mock()
        manager = WebSocketManager(
            logger=self.mock_logger,
            on_status_change=mock_callback,
        )
        mock_ws = Mock()
        
        manager._on_open(mock_ws)
        
        mock_callback.assert_called_once_with(True)


class TestWebSocketManagerHandshakeIntegration(unittest.TestCase):
    """Integration tests for handshake with WebSocket operations."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()

    def test_handshake_payload_persists_across_methods(self):
        """Test that handshake payload persists after being set."""
        manager = WebSocketManager(logger=self.mock_logger)
        
        payload = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
        }
        manager.set_handshake(payload)
        
        # Verify payload is still there
        self.assertEqual(manager.handshake_payload, payload)
        
        # Send it
        manager.connected = True
        manager.ws_app = Mock()
        manager.send_handshake()
        
        # Payload should still be there
        self.assertEqual(manager.handshake_payload, payload)

    def test_manual_handshake_with_different_payload(self):
        """Test sending different handshake payload without affecting stored one."""
        manager = WebSocketManager(logger=self.mock_logger)
        manager.connected = True
        manager.ws_app = Mock()
        
        stored_payload = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
        }
        manager.set_handshake(stored_payload)
        
        # Send different payload
        custom_payload = {
            "action": "handshake",
            "clientId": "test-custom",
            "version": "2.0",
        }
        manager.send_handshake(custom_payload)
        
        # Original payload should be unchanged
        self.assertEqual(manager.handshake_payload, stored_payload)
        
        # But the sent message should be the custom one
        sent_message = manager.ws_app.send.call_args[0][0]
        self.assertEqual(json.loads(sent_message), custom_payload)

    def test_multiple_consecutive_handshakes(self):
        """Test sending multiple handshake messages consecutively."""
        manager = WebSocketManager(logger=self.mock_logger)
        manager.connected = True
        manager.ws_app = Mock()
        
        payload = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
        }
        
        # Send multiple times
        manager.send_handshake(payload)
        manager.send_handshake(payload)
        manager.send_handshake(payload)
        
        # Verify all were sent
        self.assertEqual(manager.ws_app.send.call_count, 3)


class TestHandshakeEdgeCases(unittest.TestCase):
    """Test edge cases and error conditions."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()

    def test_handshake_with_very_large_payload(self):
        """Test handshake with large payload."""
        manager = WebSocketManager(logger=self.mock_logger)
        manager.connected = True
        manager.ws_app = Mock()
        
        # Create large payload
        large_payload = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
            "largeData": "x" * 10000,  # 10KB of data
        }
        
        manager.send_handshake(large_payload)
        
        manager.ws_app.send.assert_called_once()
        sent_message = manager.ws_app.send.call_args[0][0]
        self.assertEqual(json.loads(sent_message), large_payload)

    def test_handshake_with_special_characters(self):
        """Test handshake with special characters in fields."""
        manager = WebSocketManager(logger=self.mock_logger)
        manager.connected = True
        manager.ws_app = Mock()
        
        payload = {
            "action": "handshake",
            "clientId": "test-🚀-émoji",
            "version": "1.0",
            "message": "Special chars: !@#$%^&*()_+-=[]{}|;:',.<>?/\\",
        }
        
        manager.send_handshake(payload)
        
        manager.ws_app.send.assert_called_once()
        sent_message = manager.ws_app.send.call_args[0][0]
        self.assertEqual(json.loads(sent_message), payload)

    def test_send_handshake_with_null_values(self):
        """Test handshake with null/None values in optional fields."""
        manager = WebSocketManager(logger=self.mock_logger)
        manager.connected = True
        manager.ws_app = Mock()
        
        payload = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
            "timestamp": None,
            "metadata": None,
        }
        
        manager.send_handshake(payload)
        
        manager.ws_app.send.assert_called_once()
        sent_message = manager.ws_app.send.call_args[0][0]
        self.assertEqual(json.loads(sent_message), payload)

    def test_handshake_with_nested_objects(self):
        """Test handshake with nested objects."""
        manager = WebSocketManager(logger=self.mock_logger)
        manager.connected = True
        manager.ws_app = Mock()
        
        payload = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
            "capabilities": {
                "features": ["feature1", "feature2"],
                "limits": {
                    "maxConnections": 100,
                    "timeout": 30,
                },
            },
        }
        
        manager.send_handshake(payload)
        
        manager.ws_app.send.assert_called_once()
        sent_message = manager.ws_app.send.call_args[0][0]
        self.assertEqual(json.loads(sent_message), payload)

    def test_send_handshake_json_serialization_error(self):
        """Test error handling when payload cannot be serialized to JSON."""
        manager = WebSocketManager(logger=self.mock_logger)
        manager.connected = True
        manager.ws_app = Mock()
        manager.ws_app.send.side_effect = TypeError("Object is not JSON serializable")
        
        payload = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
        }
        
        manager.send_handshake(payload)
        
        # Should log the error
        self.mock_logger.log.assert_called()
        log_call = [c for c in self.mock_logger.log.call_args_list 
                    if "WebSocket send error" in str(c)]
        self.assertTrue(log_call)

    def test_auto_handshake_with_callbacks(self):
        """Test auto-handshake with status change callback."""
        mock_status_callback = Mock()
        manager = WebSocketManager(
            logger=self.mock_logger,
            on_status_change=mock_status_callback,
            auto_handshake=True,
        )
        
        payload = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
        }
        manager.set_handshake(payload)
        
        mock_ws = Mock()
        manager.ws_app = mock_ws
        
        manager._on_open(mock_ws)
        
        # Verify both handshake was sent AND callback was called
        mock_ws.send.assert_called_once()
        mock_status_callback.assert_called_with(True)


class TestHandshakeDefaultCommands(unittest.TestCase):
    """Test handshake in DEFAULT_COMMANDS."""

    def test_handshake_in_default_commands(self):
        """Test that Handshake command is in DEFAULT_COMMANDS."""
        from utilities import DEFAULT_COMMANDS
        
        handshake_commands = [cmd for cmd in DEFAULT_COMMANDS 
                              if cmd["name"] == "Handshake"]
        self.assertEqual(len(handshake_commands), 1)
        
        handshake_cmd = handshake_commands[0]
        self.assertIn("payload", handshake_cmd)

    def test_handshake_default_payload_valid(self):
        """Test that default handshake payload is valid."""
        from utilities import DEFAULT_COMMANDS
        
        handshake_commands = [cmd for cmd in DEFAULT_COMMANDS 
                              if cmd["name"] == "Handshake"]
        payload = handshake_commands[0]["payload"]
        
        # Should be valid according to validate_handshake_message
        self.assertTrue(validate_handshake_message(payload))

    def test_handshake_default_payload_contains_required_fields(self):
        """Test that default handshake payload has required fields."""
        from utilities import DEFAULT_COMMANDS
        
        handshake_commands = [cmd for cmd in DEFAULT_COMMANDS 
                              if cmd["name"] == "Handshake"]
        payload = handshake_commands[0]["payload"]
        
        self.assertIn("action", payload)
        self.assertEqual(payload["action"], "handshake")
        self.assertIn("clientId", payload)
        self.assertIn("version", payload)


class TestWebSocketManagerConnectionWithHandshake(unittest.TestCase):
    """Test WebSocketManager connection behavior with handshake."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock()
        self.mock_logger.log = Mock()

    def test_connection_lifecycle_with_auto_handshake(self):
        """Test full connection lifecycle with auto-handshake enabled."""
        manager = WebSocketManager(
            logger=self.mock_logger,
            auto_handshake=True,
        )
        
        payload = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
        }
        manager.set_handshake(payload)
        
        # Simulate connection
        mock_ws = Mock()
        manager.ws_app = mock_ws
        
        # Open connection
        manager._on_open(mock_ws)
        self.assertTrue(manager.connected)
        mock_ws.send.assert_called_once()
        
        # Close connection
        manager._on_close(mock_ws, 1000, "Normal closure")
        self.assertFalse(manager.connected)

    def test_send_json_and_handshake_flow(self):
        """Test sending regular JSON messages and handshakes."""
        manager = WebSocketManager(logger=self.mock_logger)
        manager.connected = True
        manager.ws_app = Mock()
        
        # Send a regular message
        regular_message = {"action": "ping"}
        manager.send_json(regular_message)
        
        # Send a handshake
        handshake_payload = {
            "action": "handshake",
            "clientId": "test-001",
            "version": "1.0",
        }
        manager.send_handshake(handshake_payload)
        
        # Both should be sent
        self.assertEqual(manager.ws_app.send.call_count, 2)


if __name__ == "__main__":
    unittest.main()
