from datetime import datetime


DEFAULT_COMMANDS = [
    {
        "name": "Handshake",
        "payload": {
            "action": "handshake",
            "clientId": "tkinter-client-001",
            "version": "1.0",
            "timestamp": "2026-03-27T12:00:00Z",
        },
    },
    {
        "name": "Ping",
        "payload": {
            "action": "ping",
            "timestamp": "2026-03-27T12:00:00Z",
        },
    },
    {
        "name": "Login",
        "payload": {
            "action": "login",
            "username": "demo_user",
            "token": "replace-me",
        },
    },
    {
        "name": "Subscribe",
        "payload": {
            "action": "subscribe",
            "channel": "events",
        },
    },
    {
        "name": "Echo",
        "payload": {
            "action": "echo",
            "message": "hello from tkinter client",
        },
    },
    {
        "name": "HTTP POST sample",
        "payload": {
            "method": "POST",
            "path": "/api/commands",
            "headers": {
                "Content-Type": "application/json",
            },
            "body": {
                "action": "status",
            },
            "timeout": 10,
        },
    },
]


def validate_handshake_message(payload: dict) -> bool:
    """Validate that a handshake message has required fields.
    
    Args:
        payload: The message payload to validate.
        
    Returns:
        True if the message is a valid handshake, False otherwise.
    """
    if not isinstance(payload, dict):
        return False
    
    action = payload.get("action")
    if action != "handshake":
        return False
    
    # Required fields for handshake
    required_fields = ["clientId", "version"]
    return all(field in payload for field in required_fields)


class AppLogger:
    def __init__(self, callback) -> None:
        self.callback = callback

    def log(self, message: str) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.callback(f"[{timestamp}] {message}\n")
