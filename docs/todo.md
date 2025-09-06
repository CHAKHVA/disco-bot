# Discord Music Bot (v1) - Project TODO Checklist

This checklist outlines all the steps required to build and deploy the Discord Music Bot as specified in the project blueprint. Mark items as complete as you finish them.

---

## Phase 1: Foundational Setup & Basic Bot

### Chunk 1.1: Environment & Project Scaffolding

- [ ] Install Python 3.10 or newer.
- [ ] Install FFmpeg and confirm it is available in the system's PATH.
- [ ] Create a new project directory (e.g., `discord-music-bot`).
- [ ] Initialize a Python virtual environment (`python -m venv venv`).
- [ ] Activate the virtual environment.
- [ ] Install initial dependencies: `pip install discord.py python-dotenv`.
- [ ] Create a new application and bot in the Discord Developer Portal.
- [ ] Enable "Server Members Intent" and "Message Content Intent" in the bot settings.
- [ ] Copy the bot token.
- [ ] Create a `.env` file in the project root.
- [ ] Add the bot token to the `.env` file (e.g., `DISCORD_TOKEN="YourTokenHere"`).
- [ ] Create a `.gitignore` file and add `.env`, `venv/`, and `__pycache__/` to it.
- [ ] Create the main application file: `bot.py`.

### Chunk 1.2: Basic Bot Connectivity & Utility Commands

- [ ] In `bot.py`, write code to load the `DISCORD_TOKEN` from the `.env` file.
- [ ] Set up the basic `discord.py` bot client, enabling both prefix (`!`) and slash commands.
- [ ] Create an `on_ready` event listener that prints a confirmation message to the console when the bot logs in.
- [ ] Implement the `ping` command (both `!ping` and `/ping`) to respond with the bot's latency.
- [ ] Implement the `about` command (both `!about` and `/about`) to show bot info (name, version, developer).
- [ ] Invite the bot to a test Discord server.
- [ ] Run the bot locally and verify that it comes online.
- [ ] Test the `ping` and `about` commands to ensure they are working correctly.

---

## Phase 2: Core Music Playback

### Chunk 2.1: Voice Channel Connectivity

- [ ] Implement logic for the bot to find the voice channel of the command author.
- [ ] Create a command (`!join` / `/join`) that makes the bot connect to the author's voice channel.
- [ ] Add error handling for when the command author is not in a voice channel.
- [ ] Create a command (`!leave` / `/leave`) that makes the bot disconnect from its current voice channel.
- [ ] Test the bot's ability to join and leave voice channels successfully.

### Chunk 2.2: Playing a Single Song from YouTube

- [ ] Install the YouTube download library: `pip install yt-dlp`.
- [ ] Create the `play` command (`!play <url>` / `/play <url>`).
- [ ] Integrate the "join voice channel" logic into the `play` command so it joins automatically.
- [ ] Use `yt-dlp` to fetch the audio source from a given YouTube URL.
- [ ] Configure `yt-dlp` options for audio-only, best quality, and non-playlist downloads.
- [ ] Use `discord.FFmpegPCMAudio` to stream the audio into the connected voice channel.
- [ ] Add error handling for invalid YouTube URLs or videos that cannot be processed.
- [ ] Test playing a song by providing a direct YouTube URL.

### Chunk 2.3: Basic Playback Control

- [ ] Implement the `pause` command (`!pause` / `/pause`) to pause the audio stream.
- [ ] Implement the `resume` command (`!resume` / `/resume`) to resume the audio stream.
- [ ] Implement the `stop` command (`!stop` / `/stop`) to halt all playback and disconnect the bot.
- [ ] Test `pause`, `resume`, and `stop` during active playback.

---

## Phase 3: Queue Management System

### Chunk 3.1: Implementing the Queue

- [ ] Design and implement the queue data structure (e.g., a dictionary mapping guild IDs to a `deque` or list).
- [ ] Modify the `play` command:
  - [ ] If a song is playing, add the new request to the guild's queue.
  - [ ] If nothing is playing, start playing the song immediately.
- [ ] Implement an `after` callback function for `voice_client.play()` that is triggered when a song finishes.
- [ ] In the `after` callback, check if there is a next song in the queue.
- [ ] If a next song exists, start playing it automatically.
- [ ] Implement the `queue` command (`!queue` / `/queue`) to display the list of upcoming tracks.
- [ ] Test adding multiple songs and verify they play in sequence.

### Chunk 3.2: Advanced Queue & Track Management

- [ ] Implement the `skip` command (`!skip` / `/skip`) to stop the current song and play the next one in the queue.
- [ ] Implement the `nowplaying` command (`!nowplaying` / `/nowplaying`) to show details of the current track (title, duration, requester).
- [ ] Upgrade the `play` command to accept a search query in addition to a URL.
- [ ] Use `yt-dlp`'s search functionality to find a video and use the first result.
- [ ] Implement the `shuffle` command (`!shuffle` / `/shuffle`) to randomize the order of songs in the queue.
- [ ] Implement the `stop` command's additional function: clear the queue when playback is stopped.

---

## Phase 4: Advanced Features & Finalization

### Chunk 4.1: Loop Modes

- [ ] Create a data structure to store the current loop mode per guild (e.g., in a dictionary).
- [ ] Implement the `loop` command (`!loop [off|one|all]` / `/loop [off|one|all]`).
- [ ] Modify the `after` callback logic to handle the three loop states:
  - [ ] **one**: Re-play the same song.
  - [ ] **all**: Add the finished song to the end of the queue.
  - [ ] **off**: Default behavior (do nothing, just play next in queue).
- [ ] Test all three loop modes to ensure they work as expected.

### Chunk 4.2: Auto-Disconnect Logic

- [ ] Implement the `on_voice_state_update` event listener.
- [ ] Inside the listener, add a check to see if the bot is the only member remaining in its voice channel. If so, make it disconnect and clear its queue.
- [ ] Implement an idle timer that starts when the bot finishes playing the last song in its queue.
- [ ] If the idle timer reaches 5 minutes, make the bot disconnect.
- [ ] Ensure the idle timer is cancelled if a new song is added to the queue while it's ticking.

### Chunk 4.3: Comprehensive Help Command & Final Touches

- [ ] Implement a dynamic `help` command (`!help` / `/help`).
- [ ] Use Discord Embeds to create a clean, readable help message.
- [ ] The help command should list all available commands with syntax and a short description.
- [ ] Perform a full review of all commands, adding robust error handling for all edge cases (e.g., user not in VC, queue is empty, invalid arguments).
- [ ] Refactor and clean up the entire codebase. Add comments where necessary to explain complex logic.

---

## Phase 5: Deployment

### Chunk 5.1: Preparing for Production

- [ ] Generate a final `requirements.txt` file from the virtual environment (`pip freeze > requirements.txt`).
- [ ] Double-check that the `.gitignore` is correctly configured.
- [ ] Create a simple startup script (e.g., `run.sh`) to automate running the bot.
- [ ] Review the entire project to ensure no sensitive data (like the token) is hardcoded.
- [ ] Initialize a Git repository and commit the project code.

### Chunk 5.2: Cloud Deployment

- [ ] Choose a cloud provider and provision a Linux VM (e.g., Ubuntu on AWS, GCP, or DigitalOcean).
- [ ] SSH into the server and install Python 3.10+, pip, Git, and FFmpeg.
- [ ] Clone your bot's repository from your Git provider (e.g., GitHub).
- [ ] On the server, create a virtual environment and install dependencies using `requirements.txt`.
- [ ] Set the `DISCORD_TOKEN` as a system-wide environment variable on the server.
- [ ] Set up a process manager like `systemd` to run the bot as a background service.
- [ ] Configure the service to automatically restart if the bot script crashes.
- [ ] Start the bot service using the process manager.
- [ ] Monitor the service's logs to check for any startup errors.
- [ ] Test the live bot in Discord to confirm it is fully operational.
