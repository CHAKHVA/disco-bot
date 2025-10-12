# Loop Modes Documentation

The Discord Bot supports three different loop modes that control how the queue behaves when songs finish playing. Each voice channel maintains its own independent loop state.

## Loop Modes Overview

### ➡️ Loop Off (Default)
- **Behavior**: Normal playback - plays through the queue once and stops
- **When queue ends**: Playback stops, bot remains connected
- **Default state**: All new voice channel connections start with loop off
- **Use case**: Standard listening sessions, playlists that should end

### 🔂 Loop One (Repeat Current)
- **Behavior**: Repeats the currently playing song indefinitely
- **When song ends**: Same song restarts immediately
- **Queue behavior**: Other songs remain in queue but don't play until loop mode changes
- **Use case**: Studying with one track, focusing on a single song

### 🔁 Loop All (Repeat Queue)
- **Behavior**: Continuously cycles through the entire queue
- **When song ends**: Song is added to the end of the queue
- **When queue completes**: Starts over from the first song that was playing when loop all was enabled
- **Use case**: Background music, continuous playlists for parties/events

## Commands

### Basic Usage
```
!loop                    # Show current loop mode
!loop off                # Disable looping (default)
!loop one                # Repeat current song
!loop all                # Repeat entire queue
```

### Slash Commands
```
/loop                    # Show current loop mode with dropdown choices
/loop mode:off           # Disable looping
/loop mode:one           # Repeat current song
/loop mode:all           # Repeat entire queue
```

## Technical Implementation

### State Management
- Loop modes are stored per voice channel ID
- State persists until bot leaves the voice channel
- Default state is `LoopMode.OFF` for new connections

### Queue Behavior

#### Loop Off Flow
```
Song 1 → Song 2 → Song 3 → [Queue Empty] → Stop
```

#### Loop One Flow
```
Song 1 → Song 1 → Song 1 → ... (indefinitely)
[Song 2, Song 3 remain in queue]
```

#### Loop All Flow
```
Song 1 → Song 2 → Song 3 → Song 1 → Song 2 → Song 3 → ... (cycle continues)
```

### Implementation Details

The loop logic is handled in the `play_next()` method:

1. **Loop One**: Replays current song without touching the queue
2. **Loop All**: Adds finished song to the end of queue before playing next
3. **Loop Off**: Standard behavior - moves to next song, stops when empty

## Visual Indicators

Loop modes are displayed in various bot responses:

- **Queue Display**: Shows current loop mode at the top
- **Now Playing**: Includes loop mode information
- **Loop Command**: Visual confirmation with icons

### Icons Used
- ➡️ Loop Off
- 🔂 Loop One
- 🔁 Loop All

## Usage Examples

### Setting Up Loop All for Background Music
```
User: !play lofi hip hop
Bot: 🎵 Now playing: **Lofi Hip Hop Radio**

User: !play jazz piano
Bot: 📝 Added to queue (Position #1): **Smooth Jazz Piano**

User: !play ambient sounds
Bot: 📝 Added to queue (Position #2): **Rain & Thunder Sounds**

User: !loop all
Bot: 🔁 Loop all - Queue will repeat when finished

# Now the 3 songs will cycle continuously
```

### Using Loop One for Study Focus
```
User: !play white noise for studying
Bot: 🎵 Now playing: **10 Hour White Noise**

User: !loop one
Bot: 🔂 Loop one - Current song will repeat

# White noise will repeat indefinitely
```

### Switching Between Loop Modes
```
User: !loop
Bot: Current loop mode: 🔁 **All**

User: !loop off
Bot: ➡️ Loop disabled - Queue will play once

User: !queue
# Queue display will show: "Loop Mode: ➡️ Off"
```

## Best Practices

### When to Use Each Mode

**Loop Off**:
- Regular music listening sessions
- Playlists meant to end naturally
- When you want background silence after music ends

**Loop One**:
- Study/work sessions with consistent background sound
- When you want to deeply focus on analyzing one song
- Sleep playlists with one calming track

**Loop All**:
- Parties or events needing continuous music
- Background music for extended periods
- When you have a perfect playlist that shouldn't end

### Performance Considerations

- Loop modes don't significantly impact bot performance
- Loop One is most memory efficient (doesn't modify queue)
- Loop All adds songs to queue dynamically but removes them from front

## Troubleshooting

### Common Issues

**Loop not working after skip/stop**:
- Loop state is preserved, check with `!loop` command
- Ensure bot is connected to voice channel
- Verify queue has songs for Loop All mode

**Loop One not repeating**:
- Check if song has finished playing
- Ensure no network issues affecting playback
- Try setting loop mode again

**Loop All stops after one cycle**:
- Verify loop mode is still set to All
- Check if someone manually cleared the queue
- Ensure bot hasn't been disconnected and reconnected

### Support Commands

```
!loop                    # Check current mode
!queue                   # Verify queue state and loop indicator
!nowplaying              # See current song and loop mode
```

## Integration with Other Features

### Compatibility
- **Shuffle**: Works with all loop modes
- **Skip**: Preserves loop state
- **Remove/Clear**: Compatible, adjusts loop behavior accordingly
- **Stop**: Clears loop state (resets to off)

### Auto-cleanup
- Loop state is automatically reset when bot leaves voice channel
- Memory is efficiently managed for long-running loop sessions
