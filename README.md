# 💬 TCP Chat Server

A multi-client terminal chat server built with Python's standard `socket` and `selectors` libraries. Multiple clients can connect simultaneously, send messages to each other in real time, and all activity is logged to a file.

---

## ✨ Features

- Multiple clients connected at the same time (non-blocking I/O with `selectors`)
- Username prompt on connection
- Broadcast messages to all connected clients
- `/mute @username` command to silence a specific user
- `/exit` command to disconnect gracefully
- Persistent chat log saved to `chat.log`
- Timestamped system messages (join, leave, mute events)

---

## 🛠️ Technologies

- **Python 3** — standard library only, no external dependencies
- `socket` — TCP connection handling
- `selectors` — non-blocking I/O multiplexing for multiple concurrent clients
- `datetime` — message timestamps

---

## ▶️ How to Run

**Start the server** in one terminal:

```bash
python server.py
```

**Connect a client** in another terminal (one per client):

```bash
python client.py
```

You can open as many client terminals as you want. Each one will be prompted for a username on connection.

---

## 💬 Commands

| Command | Description |
|---|---|
| `/mute @username` | Mutes the specified user (they can still see messages but no one hears them) |
| `/exit` | Disconnects from the chat gracefully |

---

## 📁 Project Structure

```
sockets_server/
├── server.py           # Main multi-client server
├── server2.py          # Alternative server version
├── client.py           # Interactive client
├── client2.py          # Alternative client version
├── pseudo_server.py    # Simplified server prototype
├── pseudo_client.py    # Simplified client prototype
├── clients_state.json  # Tracks connected client state
├── chat.log            # Persistent message history
└── .gitignore
```

---

## 📌 Key Implementation Details

- The server binds to `0.0.0.0:12345` and accepts connections from any IP.
- `selectors.DefaultSelector` handles all sockets in a single thread without blocking.
- Dead sockets are detected during broadcast and cleaned up automatically.
- The `pseudo_server` and `pseudo_client` files are earlier prototypes used during development.

---

*Project developed as part of the Penguin Academy backend development curriculum.*
