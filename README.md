# Discord Music Bot

A comprehensive Discord music bot with advanced queue management, loop modes, auto-disconnect features, and intelligent user experience design.

## Features

### **Music Playback**

- YouTube search and direct URL support
- High-quality audio streaming with FFmpeg
- Instant playback or intelligent queue management
- Support for various video formats and playlists

### **Advanced Queue System**

- Unlimited song queues per voice channel
- Rich embed displays with song metadata
- Position-based song removal and queue manipulation
- Queue shuffling and bulk clearing operations

### **Loop Modes**

- **Loop Off**: Normal playback (default)
- **Loop One**: Repeat current song indefinitely
- **Loop All**: Cycle through entire queue continuously

### **Smart Auto-Disconnect**

- Leaves empty channels immediately
- 5-minute idle timeout with smart detection
- Intelligent notification system
- Automatic resource cleanup

### **Playback Controls**

- Pause/Resume functionality with state tracking
- Skip to next song with queue progression
- Stop with complete queue clearing
- Real-time status updates and feedback

### **Enhanced User Experience**

- Both prefix (`!`) and slash (`/`) command support
- Rich embed responses with emojis and formatting
- Comprehensive error handling with helpful messages
- Detailed help system with command examples

## Quick Start

### Prerequisites

- Python 3.10 or higher
- FFmpeg installed on your system
- Discord Bot Token from Discord Developer Portal
- **Optional**: `uv` for faster dependency management (recommended)

### Installation

1. **Clone the repository**

   ```bash
   git clone [<repository-url>](https://github.com/CHAKHVA/disco-bot.git)
   cd disco-bot
   ```

2. **Install dependencies**

   **Option A: Using uv (recommended)**

   ```bash
   uv sync
   ```

   **Option B: Using pip**

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Setup environment variables**
   Create a `.env` file in the root directory:

   ```env
   DISCORD_TOKEN=your_bot_token_here
   ```

4. **Run the bot**

   **With uv:**

   ```bash
   uv run python main.py
   ```

   **With traditional Python:**

   ```bash
   python main.py
   ```

### Bot Permissions

Your bot needs these Discord permissions:

- **Voice Permissions**: Connect, Speak, Use Voice Activity
- **Text Permissions**: Send Messages, Embed Links, Use Slash Commands
- **General Permissions**: Read Message History, View Channels

## 📖 Usage

### Basic Commands

```bash
# Voice Channel Management
!join                    # Bot joins your voice channel
!leave                   # Bot leaves the voice channel

# Music Playback
!play <song>            # Search and play a song or add to queue
!play <URL>             # Play from YouTube URL
!pause                  # Pause current song
!resume                 # Resume paused song
!skip                   # Skip to next song
!stop                   # Stop playing and clear queue

# Queue Management
!queue                  # Show current queue with details
!nowplaying             # Show current song information
!shuffle                # Randomize queue order
!remove <position>      # Remove song at specific position
!clear                  # Clear entire queue

# Advanced Features
!loop [off|one|all]     # Set loop mode
!idle                   # Check auto-disconnect status
!help [command]         # Show help information
```
