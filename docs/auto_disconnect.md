# Auto-Disconnect Documentation

The Discord Bot includes intelligent auto-disconnect functionality to manage resources efficiently and provide a better user experience by automatically leaving voice channels when they become idle or empty.

## Overview

The auto-disconnect system monitors voice channel activity and automatically disconnects the bot in two scenarios:

1. **Empty Channel Detection**: Bot leaves immediately when all human users leave the voice channel
2. **Idle Timeout**: Bot leaves after 5 minutes of inactivity (no songs playing or queued)

## Features

### 🚪 Empty Channel Detection

**Trigger**: All human users leave the voice channel
**Action**: Immediate disconnect
**Notification**: Sends message to appropriate text channel

```
Example: "🚪 Left **Music Room** because everyone left the voice channel."
```

### ⏰ Idle Timeout

**Trigger**: 5 minutes of inactivity (no songs playing, no songs queued)
**Timer Start**: When queue becomes empty and no song is playing
**Timer Reset**: When new songs are added or playback starts
**Notification**: Sends message to appropriate text channel

```
Example: "🚪 Left **Music Room** due to 5 minutes of inactivity."
```

## Technical Implementation

### State Management

The system tracks several states per voice channel:

- **Idle Timers**: `asyncio.Task` objects managing timeout countdowns
- **Warning Flags**: Track if idle warnings have been sent
- **Channel Monitoring**: Voice state updates for member join/leave detection

### Timer Logic

#### Timer Start Conditions
- Queue becomes empty after a song finishes
- Stop command is used
- Bot finishes playing all queued songs

#### Timer Cancel Conditions
- New song starts playing
- Song is added to queue
- User joins the voice channel
- Bot is manually disconnected

#### Timer Reset Conditions
- Any activity that cancels the timer automatically starts a fresh 5-minute countdown

### Channel Detection Logic

```python
# Count human members (exclude bots)
human_members = [member for member in voice_client.channel.members if not member.bot]

if len(human_members) == 0:
    # Disconnect - no humans left
```

## Notification System

### Channel Selection Priority

The bot attempts to find the most appropriate text channel for notifications:

1. **Preferred Channels** (in order):
   - Channels containing "music" in the name
   - Channels containing "general" in the name
   - Channels containing "bot" in the name
   - Channels containing "commands" in the name

2. **Fallback**: First available channel where bot has send permissions

3. **No Notification**: If no suitable channel is found

### Permission Checking

- Verifies `send_messages` permission before attempting notification
- Gracefully handles permission errors without crashing

## Integration with Music Features

### Queue Management
- Auto-disconnect state is cleaned up when queue is cleared
- Loop modes don't prevent idle timeout (empty queue still triggers timer)
- Shuffle operations don't affect idle timer

### Playback Controls
- **Play**: Cancels idle timer when song starts
- **Stop**: Starts idle timer immediately
- **Pause/Resume**: Doesn't affect idle timer (song still "playing")
- **Skip**: Idle timer behavior depends on queue state after skip

## Configuration

### Timeout Duration
```python
self.idle_timeout = 300  # 5 minutes in seconds
```

### Customization Options

The timeout duration can be modified by changing the `idle_timeout` value:

- **Default**: 300 seconds (5 minutes)
- **Recommended Range**: 180-600 seconds (3-10 minutes)
- **Consider**: Server activity level and user preferences

## Usage Examples

### Scenario 1: Empty Channel
```
# Users are listening to music
User1: !play awesome song
Bot: 🎵 Now playing: **Awesome Song**

# Everyone leaves voice channel
# Bot immediately detects empty channel
Bot: 🚪 Left **Music Room** because everyone left the voice channel.
```

### Scenario 2: Idle Timeout
```
# Music finishes playing
Bot: [Song ends, queue is empty]
# Bot starts 5-minute idle timer

# 5 minutes pass with no activity
Bot: 🚪 Left **Music Room** due to 5 minutes of inactivity.
```

### Scenario 3: Timer Reset
```
# Music finishes, idle timer starts
Bot: [Song ends, idle timer begins]

# 3 minutes later, user adds song
User: !play another song
Bot: 🎵 Now playing: **Another Song**
# Idle timer is cancelled and reset
```

## Error Handling

### Network Issues
- Connection errors during disconnect are logged but don't prevent cleanup
- State cleanup occurs even if notification fails

### Permission Issues
- Missing text channel permissions don't prevent voice disconnect
- Graceful fallback when no suitable notification channel exists

### Concurrent Operations
- Thread-safe timer management prevents race conditions
- Proper cancellation of existing timers before starting new ones

## Troubleshooting

### Bot Doesn't Leave Empty Channel
1. Check if bot has proper voice permissions
2. Verify voice state update events are being received
3. Look for error messages in bot logs

### Idle Timer Not Working
1. Confirm queue is actually empty (`!queue` command)
2. Check if loop mode is preventing timeout
3. Verify no background processes are keeping bot "active"

### No Notifications Sent
1. Check bot permissions in text channels
2. Verify text channels exist in the server
3. Confirm bot has access to view channel list

## Best Practices

### Server Setup
- Ensure bot has appropriate permissions in both voice and text channels
- Create dedicated music/bot channels for cleaner notifications
- Consider server-specific timeout preferences

### User Behavior
- Use `!stop` command when finished listening (triggers immediate idle timer)
- Don't rely on auto-disconnect for immediate resource freeing
- Understand that paused music still counts as "active"

## Performance Considerations

### Resource Usage
- Minimal overhead from idle timers (single asyncio task per channel)
- Efficient cleanup prevents memory leaks
- Voice state monitoring uses Discord.py events (no polling)

### Scalability
- Independent timers per voice channel
- No cross-server interference
- Automatic cleanup when bot leaves servers

## Security & Privacy

### Data Handling
- No persistent storage of voice activity
- Timers are cleared on disconnect
- No logging of user voice state changes

### Permission Respect
- Only sends notifications where explicitly permitted
- Respects channel visibility and access controls
- No unauthorized access attempts
