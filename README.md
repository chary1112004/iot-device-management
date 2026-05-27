# 🚀 Tkinter WebSocket + HTTP Client

A lightweight Python 3 desktop client built with `tkinter` for testing
and interacting with servers via **WebSocket** and **HTTP**.

This tool is designed for developers who need a simple UI to send
JSON-based commands, debug APIs, and monitor responses in real time.

------------------------------------------------------------------------

## ✨ Features

-   🧩 **User-friendly GUI (Tkinter)**
-   ⚡ **WebSocket support**
    -   Connect / Disconnect
    -   Send JSON messages
    -   **Handshake protocol** - Automatic or manual handshake on connection
    -   Real-time response logging
-   🌐 **HTTP client**
    -   Send customizable HTTP requests (method, headers, body)
-   📋 **Command input**
    -   Paste or edit JSON commands easily
-   🎯 **Quick presets**
    -   6 selectable default commands for fast testing (including Handshake)
-   🤝 **Handshake support**
    -   Validated handshake messages with clientId and version
    -   Auto-send or manual trigger
-   🪵 **Live logging panel**
    -   Displays connection status, requests, responses, and errors
-   🧵 **Non-blocking UI**
    -   WebSocket and HTTP run in background threads
-   ✅ **JSON validation before sending**

------------------------------------------------------------------------

## 🗂 Project Structure

```
tk_ws_http_client/
├── main.py              # Entry point
├── ui.py                # UI implementation with Tkinter
├── ws_client.py         # WebSocket client with handshake support
├── http_client.py       # HTTP client
├── utilities.py         # Utilities (logger, default commands, validation)
├── requirements.txt     # Dependencies
└── README.md            # This file
```

------------------------------------------------------------------------

## ⚙️ Requirements

-   Python **3.10+**
-   tkinter (included with Python, Linux may need python3-tk)

------------------------------------------------------------------------

## 📦 Installation

```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

------------------------------------------------------------------------

## ▶️ Run

```bash
python main.py
```

------------------------------------------------------------------------

## 🧪 Usage

### WebSocket - Handshake

The **Handshake** message is automatically available in the default commands. Use it to initiate
a handshake with the server after connecting:

1. Click **Connect**
2. Select **Handshake** preset (or manually enter a handshake message)
3. Click **Send**

Handshake message format:

```json
{
  "action": "handshake",
  "clientId": "tkinter-client-001",
  "version": "1.0",
  "timestamp": "2026-03-27T12:00:00Z"
}
```

**Required fields:**
- `action`: Must be `"handshake"`
- `clientId`: Unique client identifier
- `version`: Client version

**Optional fields:**
- `timestamp`: ISO 8601 formatted timestamp
- Any custom fields required by your server

### WebSocket - Other Commands

-   Enter URL: ws://localhost:8765/ws
-   Click Connect → Select Command → Send → Disconnect

Example Ping command:

```json
{
  "action": "ping",
  "timestamp": "2026-03-27T12:00:00Z"
}
```

### HTTP

```json
{
  "method": "POST",
  "path": "/api/commands",
  "headers": {"Content-Type": "application/json"},
  "body": {"action": "status"},
  "timeout": 10
}
```

------------------------------------------------------------------------

## 🛠 Tech Stack

-   Python
-   Tkinter
-   requests
-   websocket-client

------------------------------------------------------------------------

## 📄 License

Free to use and modify.
