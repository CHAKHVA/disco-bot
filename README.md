# Discord Music Bot 🎵

A comprehensive Discord music bot with advanced queue management, loop modes, auto-disconnect features, and intelligent user experience design.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Discord.py](https://img.shields.io/badge/Discord.py-2.0%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ Features

### 🎵 **Music Playback**

- YouTube search and direct URL support
- High-quality audio streaming with FFmpeg
- Instant playback or intelligent queue management
- Support for various video formats and playlists

### 📝 **Advanced Queue System**

- Unlimited song queues per voice channel
- Rich embed displays with song metadata
- Position-based song removal and queue manipulation
- Queue shuffling and bulk clearing operations

### 🔁 **Loop Modes**

- **Loop Off**: Normal playback (default)
- **Loop One**: Repeat current song indefinitely
- **Loop All**: Cycle through entire queue continuously

### ⏰ **Smart Auto-Disconnect**

- Leaves empty channels immediately
- 5-minute idle timeout with smart detection
- Intelligent notification system
- Automatic resource cleanup

### 🎛️ **Playback Controls**

- Pause/Resume functionality with state tracking
- Skip to next song with queue progression
- Stop with complete queue clearing
- Real-time status updates and feedback

### 💬 **Enhanced User Experience**

- Both prefix (`!`) and slash (`/`) command support
- Rich embed responses with emojis and formatting
- Comprehensive error handling with helpful messages
- Detailed help system with command examples

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- FFmpeg installed on your system
- Discord Bot Token from Discord Developer Portal

### Installation

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd disco-bot
   ```

2. **Create virtual environment** (recommended)

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Setup environment variables**
   Create a `.env` file in the root directory:

   ```env
   DISCORD_TOKEN=your_bot_token_here
   ```

5. **Run the bot**
   ```bash
   python bot.py
   ```

### Bot Permissions

Your bot needs these Discord permissions:

- **Voice Permissions**: Connect, Speak, Use Voice Activity
- **Text Permissions**: Send Messages, Embed Links, Use Slash Commands
- **General Permissions**: Read Message History, View Channels

**Recommended Permission Integer**: `3148800`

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

### Example Usage

```bash
# Start playing music
!join
!play never gonna give you up
!play https://youtube.com/watch?v=dQw4w9WgXcQ

# Manage your queue
!queue                  # View current songs
!shuffle               # Mix up the order
!loop all              # Repeat the entire queue
!remove 2              # Remove second song

# Get help
!help                  # Show all commands
!help play             # Detailed help for play command
```

## 🔧 Advanced Features

### Loop Modes

| Mode    | Icon | Behavior                                 | Use Case          |
| ------- | ---- | ---------------------------------------- | ----------------- |
| **Off** | ➡️   | Normal playback, stops when queue ends   | Regular listening |
| **One** | 🔂   | Repeats current song indefinitely        | Study/focus music |
| **All** | 🔁   | Cycles through entire queue continuously | Background music  |

### Auto-Disconnect System

- **Empty Channel**: Immediately leaves when all humans exit
- **Idle Timeout**: Disconnects after 5 minutes of inactivity
- **Smart Notifications**: Finds appropriate channels for status updates
- **Resource Management**: Automatic cleanup prevents memory leaks

## 🏗️ Architecture

### Technology Stack

- **Framework**: Discord.py with async/await patterns
- **Audio Processing**: FFmpeg with PCM streaming
- **Music Source**: yt-dlp for YouTube integration
- **State Management**: In-memory queues with per-channel isolation

### Project Structure

```
disco-bot/
├── bot.py                 # Main bot entry point
├── cogs/
│   ├── music.py          # Core music functionality
│   └── general.py        # General bot commands
├── docs/                 # Comprehensive documentation
│   ├── complete_guide.md # Full user and admin guide
│   ├── queue_system.md   # Queue management details
│   ├── loop_modes.md     # Loop functionality
│   └── auto_disconnect.md # Auto-disconnect system
├── .env.example          # Environment template
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## 🛠️ Development

### Running in Development Mode

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run with debug logging
DISCORD_DEBUG=1 python bot.py

# Run tests
python -m pytest tests/
```

### Adding New Features

1. Create feature branch: `git checkout -b feature/your-feature`
2. Implement changes in appropriate cog
3. Add tests and update documentation
4. Submit pull request with detailed description

## 🐛 Troubleshooting

### Common Issues

**Bot won't join voice channel**

- Verify bot has Connect permission
- Check if voice channel is full
- Ensure you're in a voice channel

**No audio output**

- Confirm bot has Speak permission
- Verify FFmpeg installation
- Check voice channel region settings

**Commands not responding**

- Verify bot has Send Messages permission
- Check bot online status
- Use `!help` to test basic functionality

**Queue issues**

- Use `!queue` to check current state
- Verify loop mode with `!loop`
- Try `!clear` to reset queue state

### Error Messages

| Error                               | Cause              | Solution                   |
| ----------------------------------- | ------------------ | -------------------------- |
| "You need to be in a voice channel" | User not in voice  | Join voice channel first   |
| "Could not find any results"        | Invalid search/URL | Try different search terms |
| "Video unavailable"                 | Restricted content | Use alternative song/URL   |

## 📊 Performance

### Resource Usage

- **Memory**: 50-100MB typical usage
- **CPU**: Low idle, moderate during playback
- **Network**: Direct streaming (no local storage)
- **Scalability**: Supports multiple servers independently

### Optimization Features

- Efficient queue management with deques
- Automatic state cleanup on disconnect
- Smart caching of frequently accessed data
- Asynchronous operations for responsiveness

## 🤝 Contributing

### Getting Started

1. Fork the repository
2. Create feature branch
3. Make your changes
4. Add tests and documentation
5. Submit pull request

### Code Style

- Follow PEP 8 Python style guidelines
- Use async/await for Discord operations
- Include docstrings for all functions
- Add type hints where appropriate

### Pull Request Guidelines

- Provide clear description of changes
- Include tests for new functionality
- Update documentation as needed
- Ensure all tests pass

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Discord.py**: Excellent Python wrapper for Discord API
- **yt-dlp**: Powerful YouTube video/audio extraction
- **FFmpeg**: Essential audio processing toolkit
- **Community**: Users and contributors who shaped this bot

## 📞 Support

- **Documentation**: Check `/docs` folder for detailed guides
- **Issues**: Report bugs via GitHub Issues
- **Help Command**: Use `!help` in Discord for quick reference
- **Community**: Join our Discord server for support

---

Built with ❤️ for the Discord community. Happy listening! 🎶
