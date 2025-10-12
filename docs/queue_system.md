# Queue Management System

The Discord Bot now features a comprehensive queue management system that allows multiple songs to be queued and played automatically.

## How It Works

### Data Structure

- **Queue Storage**: Each voice channel has its own queue stored as a `deque` (double-ended queue)
- **Song Objects**: Each song contains:
  - Title
  - URL (for streaming)
  - Requester (who added the song)
  - Duration (if available)

### Auto-Play Mechanism

- When a song finishes, the bot automatically plays the next song in the queue
- Uses Discord.py's `after` callback to handle transitions between songs
- Queues are automatically cleaned up when the bot leaves a voice channel

## Commands

### Queue Management

- `!queue` or `/queue` - Display the current queue
- `!skip` or `/skip` - Skip the current song and play the next one
- `!nowplaying` or `!np` / `/nowplaying` - Show detailed info about the current song
- `!shuffle` or `/shuffle` - Randomize the order of songs in the queue
- `!remove <position>` or `!rm <position>` / `/remove <position>` - Remove a song from the queue by position
- `!clear` or `/clear` - Clear all songs from the queue

### Modified Commands

- `!play <song>` or `/play <song>` - Now adds to queue if music is already playing; supports both URLs and search queries
- `!stop` or `/stop` - Now clears the entire queue in addition to stopping playback

## Features

### Smart Queueing

```
If nothing is playing:
  → Song plays immediately

If music is already playing:
  → Song is added to queue
  → Shows queue position
```

### Rich Queue Display

The `!queue` command shows:

- Currently playing song with requester info
- Up to 10 upcoming songs in the queue
- Song duration (when available)
- Total number of songs in queue

### Example Queue Display

```
🎵 Music Queue

🎵 Now Playing
**Rick Astley - Never Gonna Give You Up** (3:33)
Requested by: @Username

📝 Up Next (3 songs)
1. **Queen - Bohemian Rhapsody** (5:55)
   Requested by: @User2
2. **The Beatles - Hey Jude** (7:11)
   Requested by: @User3
3. **Led Zeppelin - Stairway to Heaven** (8:02)
   Requested by: @User1
```

## Implementation Details

### Queue Structure

```python
# Dictionary mapping voice channel IDs to song queues
self.queues: Dict[int, deque] = {}

# Track currently playing songs per channel
self.now_playing: Dict[int, Optional[Song]] = {}
```

### Song Class

```python
@dataclass
class Song:
    title: str
    url: str
    requester: discord.Member
    duration: Optional[int] = None
```

### Auto-Play Flow

1. Song finishes playing
2. `after` callback is triggered
3. `play_next()` method is called
4. Next song is popped from queue
5. New song starts playing with its own `after` callback

## Usage Examples

### Adding Multiple Songs

```
User: !play never gonna give you up
Bot: 🎵 Now playing: **Rick Astley - Never Gonna Give You Up**

User: !play bohemian rhapsody
Bot: 📝 Added to queue (Position #1): **Queen - Bohemian Rhapsody**

User: !play hey jude
Bot: 📝 Added to queue (Position #2): **The Beatles - Hey Jude**
```

### Viewing Queue

```
User: !queue
Bot: [Shows rich embed with current song and upcoming songs]
```

### Current Song Information

```
User: !nowplaying
Bot: [Shows detailed embed with current song info, duration, requester, status]
```

### Queue Management

```
User: !shuffle
Bot: 🔀 Shuffled 5 songs in the queue!

User: !remove 2
Bot: 🗑️ Removed **The Beatles - Hey Jude** from position 2

User: !clear
Bot: 🧹 Cleared 3 songs from the queue!
```

### Skipping Songs

```
User: !skip
Bot: ⏭️ Skipped **Rick Astley - Never Gonna Give You Up** - Playing next song...
```

## Error Handling

The system includes comprehensive error handling for:

- Empty queues
- Disconnected voice clients
- Failed song extractions
- Network errors during playback

- Memory Management

- Queues are automatically cleared when the bot leaves a voice channel
- Completed songs are removed from memory
- Only essential song metadata is stored

## Advanced Features

### Now Playing Command

The `!nowplaying` (or `!np`) command provides detailed information about the current track:

- Song title and duration
- Requester information
- Current playback status (Playing/Paused)
- Number of songs remaining in queue
- Elegant embed formatting with Spotify-green color scheme

### Shuffle Functionality

The `!shuffle` command randomizes the queue order while preserving:

- The currently playing song (not affected)
- All song metadata and requester information
- Requires at least 2 songs in queue to execute

### Selective Song Removal

The `!remove <position>` command allows precise queue management:

- Remove songs by their position number (1-indexed)
- Maintains queue integrity and updates positions
- Provides clear feedback about which song was removed

### Queue Clearing

The `!clear` command provides instant queue management:

- Removes all queued songs (not the currently playing song)
- Shows count of cleared songs for confirmation
- Maintains the currently playing track

### Enhanced Search Capabilities

The play command intelligently handles both:

- **Direct URLs**: YouTube, Spotify, SoundCloud links
- **Search Queries**: Automatically searches YouTube and selects the best match
- **Smart Detection**: Automatically determines if input is URL or search term

### Example Advanced Workflow

```
User: !play relaxing music
Bot: 🎵 Now playing: **Relaxing Piano Music - 3 Hours**

User: !play https://youtube.com/watch?v=dQw4w9WgXcQ
Bot: 📝 Added to queue (Position #1): **Rick Astley - Never Gonna Give You Up**

User: !play lofi hip hop
Bot: 📝 Added to queue (Position #2): **Lofi Hip Hop Radio - Beats to Relax**

User: !shuffle
Bot: 🔀 Shuffled 2 songs in the queue!

User: !nowplaying
Bot: [Rich embed showing current track details]

User: !remove 1
Bot: 🗑️ Removed **Lofi Hip Hop Radio - Beats to Relax** from position 1
```
