🎵 Discord Music Bot Specification (v1)

1. Overview

A Python-based Discord music bot that plays music from YouTube, supports both prefix (!) and slash (/) commands, and provides essential playback and queue management features. The bot is designed for per-voice-channel queues, with global configuration and auto-disconnect behavior.

---

2. Features

Core Music Features

- Play music from YouTube (via URL or search query)

- Pause, resume, stop playback

- Skip current track

- Queue management (add, view, shuffle)

- Loop modes: off, one, all

- Now Playing info (title, duration, requester)

Behavior

- Per-voice-channel queues (independent queues for each channel)

- Auto-disconnect when:
  - Everyone leaves the voice channel

  - Idle for 5 minutes with no music playing

- Global configuration (applies to all servers):
  - Prefix: !

  - Default volume: 100%

  - Idle timeout: 5 minutes

  - Permissions: all users can use all commands

Utility Features

- help → list all commands and usage

- ping → show bot latency

- about → show bot info (name, version, developer)

---

3. Command List

Music Commands

- !play <url|search> / /play → play from YouTube (URL or search query)

- !pause / /pause → pause playback

- !resume / /resume → resume playback

- !stop / /stop → stop playback and clear queue

- !skip / /skip → skip current track

- !queue / /queue → show current queue

- !shuffle / /shuffle → shuffle queue

- !loop [off|one|all] / /loop → set loop mode

- !nowplaying / /nowplaying → show current track info

Utility Commands

- !help / /help → list all commands

- !ping / /ping → show latency

- !about / /about → show bot info

---

4. Tech Stack

- Language: Python 3.10+

- Discord Library: discord.py (latest stable)

- YouTube Integration: yt-dlp

- Audio Processing: FFmpeg

- Environment:
  - Local development (Windows/Linux/Mac)

  - Cloud hosting for production (AWS, GCP, DigitalOcean, etc.)

---

5. Architecture

- Command Handler: Supports both prefix (!) and slash (/) commands

- Queue System:
  - One queue per voice channel

  - Stores track metadata (title, URL, duration, requester)

- Player Manager:
  - Handles playback, pause/resume, skip, stop

  - Manages loop modes and shuffle

- Auto-Disconnect Logic:
  - Triggered when channel empty or idle for 5 minutes

- Error Handling:
  - Graceful error messages for invalid commands, missing permissions, or playback errors

---

6. Deployment

- Development: Run locally with Python

- Production: Deploy to cloud hosting (Linux VM recommended)

- Requirements:
  - Python 3.10+

  - FFmpeg installed and available in system PATH

  - Discord bot token stored securely (e.g., environment variable)

---

7. Future Enhancements (v2+ ideas)

- Playlist support (YouTube playlists)

- Lyrics lookup

- Per-server configuration (custom prefix, volume, timeout)

- Role-based permissions

- Web dashboard for managing queues/settings
