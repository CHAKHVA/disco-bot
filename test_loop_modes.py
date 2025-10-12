#!/usr/bin/env python3
"""
Simple test file to validate loop logic for the Discord bot.
This file tests the core loop functionality without requiring Discord.py setup.
"""

from collections import deque
from dataclasses import dataclass
from enum import Enum
from typing import Dict, Optional


class LoopMode(Enum):
    OFF = "off"
    ONE = "one"
    ALL = "all"


@dataclass
class Song:
    title: str
    url: str
    requester: str
    duration: Optional[int] = None


class MockMusicPlayer:
    """Mock version of the music system for testing loop logic"""

    def __init__(self):
        self.queues: Dict[int, deque] = {}
        self.now_playing: Dict[int, Optional[Song]] = {}
        self.loop_modes: Dict[int, LoopMode] = {}
        self.playback_log: list = []  # Track what gets played for testing

    def get_queue(self, channel_id: int) -> deque:
        """Get or create a queue for a voice channel"""
        if channel_id not in self.queues:
            self.queues[channel_id] = deque()
        return self.queues[channel_id]

    def clear_queue(self, channel_id: int):
        """Clear queue and now playing for a voice channel"""
        if channel_id in self.queues:
            self.queues[channel_id].clear()
        self.now_playing[channel_id] = None
        self.loop_modes[channel_id] = LoopMode.OFF

    def play_next(self, channel_id: int):
        """Simulate playing the next song in the queue"""
        queue = self.get_queue(channel_id)
        loop_mode = self.loop_modes.get(channel_id, LoopMode.OFF)
        current_song = self.now_playing.get(channel_id)

        # Handle loop modes
        if current_song and loop_mode == LoopMode.ONE:
            # Loop one: replay the current song
            self.playback_log.append(f"Playing (Loop One): {current_song.title}")
            return current_song.title
        elif current_song and loop_mode == LoopMode.ALL:
            # Loop all: add current song to end of queue
            queue.append(current_song)

        if queue:
            song = queue.popleft()
            self.now_playing[channel_id] = song
            self.playback_log.append(f"Playing: {song.title}")
            return song.title
        else:
            # No more songs in queue
            self.now_playing[channel_id] = None
            self.playback_log.append("Queue empty - stopping")
            return None

    def add_song(self, channel_id: int, song: Song):
        """Add a song to the queue"""
        queue = self.get_queue(channel_id)
        if self.now_playing.get(channel_id) is None:
            # Nothing playing, start immediately
            self.now_playing[channel_id] = song
            self.playback_log.append(f"Playing immediately: {song.title}")
        else:
            # Add to queue
            queue.append(song)
            self.playback_log.append(f"Added to queue: {song.title}")

    def set_loop_mode(self, channel_id: int, mode: LoopMode):
        """Set loop mode for a channel"""
        self.loop_modes[channel_id] = mode
        self.playback_log.append(f"Loop mode set to: {mode.value}")


def test_loop_off():
    """Test normal playback (loop off)"""
    print("\n=== Testing Loop Off ===")
    player = MockMusicPlayer()
    channel_id = 123

    # Add some songs
    player.add_song(channel_id, Song("Song 1", "url1", "user1"))
    player.add_song(channel_id, Song("Song 2", "url2", "user2"))
    player.add_song(channel_id, Song("Song 3", "url3", "user3"))

    # Set loop mode to off (default)
    player.set_loop_mode(channel_id, LoopMode.OFF)

    # Simulate song endings
    print("Song 1 finishes...")
    player.play_next(channel_id)

    print("Song 2 finishes...")
    player.play_next(channel_id)

    print("Song 3 finishes...")
    result = player.play_next(channel_id)

    print("\nPlayback log:")
    for log in player.playback_log:
        print(f"  {log}")

    assert result is None, "Should stop when queue is empty"
    print("✅ Loop Off test passed!")


def test_loop_one():
    """Test repeat current song"""
    print("\n=== Testing Loop One ===")
    player = MockMusicPlayer()
    channel_id = 123

    # Add songs
    player.add_song(channel_id, Song("Song 1", "url1", "user1"))
    player.add_song(channel_id, Song("Song 2", "url2", "user2"))

    # Set loop mode to one
    player.set_loop_mode(channel_id, LoopMode.ONE)

    # Simulate song ending multiple times
    for i in range(3):
        print(f"Song 1 finishes (iteration {i + 1})...")
        result = player.play_next(channel_id)
        assert result == "Song 1", f"Should keep playing Song 1, got {result}"

    print("\nPlayback log:")
    for log in player.playback_log:
        print(f"  {log}")

    # Verify Song 2 is still in queue
    queue = player.get_queue(channel_id)
    assert len(queue) == 1, "Song 2 should still be in queue"
    assert queue[0].title == "Song 2", "Song 2 should be waiting in queue"

    print("✅ Loop One test passed!")


def test_loop_all():
    """Test repeat entire queue"""
    print("\n=== Testing Loop All ===")
    player = MockMusicPlayer()
    channel_id = 123

    # Add songs
    player.add_song(channel_id, Song("Song 1", "url1", "user1"))
    player.add_song(channel_id, Song("Song 2", "url2", "user2"))
    player.add_song(channel_id, Song("Song 3", "url3", "user3"))

    # Set loop mode to all
    player.set_loop_mode(channel_id, LoopMode.ALL)

    expected_sequence = ["Song 2", "Song 3", "Song 1", "Song 2", "Song 3"]

    # Simulate multiple song endings
    for i, expected in enumerate(expected_sequence):
        print(f"Current song finishes (step {i + 1})...")
        result = player.play_next(channel_id)
        assert result == expected, f"Expected {expected}, got {result}"

    print("\nPlayback log:")
    for log in player.playback_log:
        print(f"  {log}")

    # Verify queue still has songs (cycling)
    queue = player.get_queue(channel_id)
    assert len(queue) > 0, "Queue should not be empty in loop all mode"

    print("✅ Loop All test passed!")


def test_loop_mode_switching():
    """Test switching between loop modes"""
    print("\n=== Testing Loop Mode Switching ===")
    player = MockMusicPlayer()
    channel_id = 123

    # Add songs
    player.add_song(channel_id, Song("Song 1", "url1", "user1"))
    player.add_song(channel_id, Song("Song 2", "url2", "user2"))

    # Start with loop one
    player.set_loop_mode(channel_id, LoopMode.ONE)
    result1 = player.play_next(channel_id)
    assert result1 == "Song 1", "Should repeat Song 1"

    # Switch to loop off
    player.set_loop_mode(channel_id, LoopMode.OFF)
    result2 = player.play_next(channel_id)
    assert result2 == "Song 2", "Should play Song 2 after switching to loop off"

    # Queue should now be empty
    result3 = player.play_next(channel_id)
    assert result3 is None, "Should stop after Song 2 in loop off mode"

    print("\nPlayback log:")
    for log in player.playback_log:
        print(f"  {log}")

    print("✅ Loop Mode Switching test passed!")


def main():
    """Run all tests"""
    print("Starting Loop Mode Tests...")

    try:
        test_loop_off()
        test_loop_one()
        test_loop_all()
        test_loop_mode_switching()

        print("\n🎉 All tests passed! Loop mode implementation is working correctly.")

    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        return False
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        return False

    return True


if __name__ == "__main__":
    main()
