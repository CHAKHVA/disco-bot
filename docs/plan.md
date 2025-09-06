### **Project Blueprint: Discord Music Bot (v1)**

This blueprint covers the entire process from setting up the development environment to deploying a functional music bot.

**Phase 1: Foundational Setup & Basic Bot**

This phase focuses on getting the basic bot online and responding to simple commands.

- **Chunk 1.1: Environment & Project Scaffolding**
  - **Goal:** Prepare the development environment and create the initial project structure.
  - **Steps:**
    1.  Install Python 3.10 or newer.
    2.  Install FFmpeg and ensure it's added to the system's PATH.
    3.  Create a project directory.
    4.  Set up a virtual environment (`python -m venv venv`).
    5.  Activate the virtual environment.
    6.  Install initial Python libraries: `pip install discord.py python-dotenv`.
    7.  Create a Discord application and bot in the Discord Developer Portal to get a bot token.
    8.  Create a `.env` file to securely store the bot token (`DISCORD_TOKEN=your_token_here`).
    9.  Create the main bot file (e.g., `bot.py`).

- **Chunk 1.2: Basic Bot Connectivity & Utility Commands**
  - **Goal:** Get the bot to log into Discord and respond to basic utility commands.
  - **Steps:**
    1.  In `bot.py`, write the code to load the token from the `.env` file.
    2.  Implement the basic bot client with both prefix (`!`) and slash command support.
    3.  Create an `on_ready` event to confirm the bot has logged in successfully.
    4.  Implement the `ping` command (for both prefix and slash) to show bot latency.
    5.  Implement the `about` command (for both prefix and slash) to display bot information.
    6.  Run the bot locally and test these commands in a Discord server.

**Phase 2: Core Music Playback**

This phase introduces the fundamental music playing capabilities.

- **Chunk 2.1: Voice Channel Connectivity**
  - **Goal:** Enable the bot to join and leave the voice channel of the user who invokes a command.
  - **Steps:**
    1.  Create a `join` command (can be integrated into `play` later) that makes the bot find the command author's voice channel and connect to it.
    2.  Implement error handling for cases where the user is not in a voice channel.
    3.  Create a `leave` command that disconnects the bot from its current voice channel.
    4.  Test the bot's ability to join and leave various voice channels.

- **Chunk 2.2: Playing a Single Song from YouTube**
  - **Goal:** Implement the ability to play a single audio stream from a YouTube URL.
  - **Steps:**
    1.  Install the necessary libraries: `pip install yt-dlp`.
    2.  Modify the `play` command:
        - It should first ensure the bot is in the user's voice channel (re-using logic from Chunk 2.1).
        - Take a YouTube URL as an argument.
        - Use `yt-dlp` to get the direct audio stream URL.
        - Use `discord.py`'s `FFmpegPCMAudio` to stream the audio to the voice channel.
    3.  Implement basic error handling for invalid YouTube URLs.
    4.  Test by playing a song using a direct YouTube link.

- **Chunk 2.3: Basic Playback Control**
  - **Goal:** Add commands to manage the currently playing track.
  - **Steps:**
    1.  Implement the `pause` command to pause the audio stream.
    2.  Implement the `resume` command to resume a paused stream.
    3.  Implement the `stop` command to halt playback and disconnect the bot.
    4.  Thoroughly test the pause, resume, and stop functionality during playback.

**Phase 3: Queue Management System**

This phase expands the bot from a single-track player to a multi-track queue-based system.

- **Chunk 3.1: Implementing the Queue**
  - **Goal:** Create a data structure to manage a queue of songs for each voice channel.
  - **Steps:**
    1.  Design a queue system. A dictionary where keys are voice channel IDs and values are lists (or deques) of song objects is a good approach.
    2.  Modify the `play` command:
        - If a song is already playing, add the new song request to the queue for that channel.
        - If nothing is playing, start playing the requested song immediately.
    3.  Create a mechanism (e.g., an `after` callback in `voice_client.play()`) that automatically plays the next song in the queue when the current one finishes.
    4.  Implement the `queue` command to display the list of songs currently in the channel's queue.

- **Chunk 3.2: Advanced Queue & Track Management**
  - **Goal:** Add more sophisticated queue and track control features.
  - **Steps:**
    1.  Implement the `skip` command to stop the current song and play the next one in the queue.
    2.  Implement the `nowplaying` command to show information about the currently playing track (title, requester).
    3.  Enhance the `play` command to accept search queries in addition to URLs, using `yt-dlp` to search YouTube and select the first result.
    4.  Implement the `shuffle` command to randomize the order of tracks in the queue.

**Phase 4: Advanced Features & Finalization**

This phase introduces looping, auto-disconnection, and polishes the user experience.

- **Chunk 4.1: Loop Modes**
  - **Goal:** Implement different looping behaviors for the queue.
  - **Steps:**
    1.  Implement the `loop` command with sub-options: `off`, `one`, `all`.
    2.  Modify the "next track" logic:
        - **Off:** Default behavior (move to the next song, stop when the queue is empty).
        - **One:** When a song finishes, add it back to the front of the queue and play it again.
        - **All:** When a song finishes, add it to the back of the queue.
    3.  Store the loop state on a per-channel basis.

- **Chunk 4.2: Auto-Disconnect Logic**
  - **Goal:** Make the bot automatically leave voice channels when idle or empty.
  - **Steps:**
    1.  Implement a check in the `on_voice_state_update` event to see if the bot is the only member left in a voice channel. If so, disconnect and clear the queue.
    2.  Create a timer that starts when the queue is empty and the bot is not playing. If the timer reaches the 5-minute idle timeout, disconnect the bot. This timer should be reset whenever a new song is played.

- **Chunk 4.3: Comprehensive Help Command & Final Touches**
  - **Goal:** Provide clear documentation for users and perform a final review.
  - **Steps:**
    1.  Implement a detailed `help` command that lists all available commands and their usage for both prefix and slash commands.
    2.  Review all commands for consistency and user-friendliness.
    3.  Add comprehensive error handling to all commands to provide clear feedback to the user (e.g., "You must be in a voice channel to use this command," "Invalid YouTube URL").
    4.  Clean up the code, add comments, and ensure it adheres to good practices.

**Phase 5: Deployment**

This phase covers preparing the bot for and deploying it to a production environment.

- **Chunk 5.1: Preparing for Production**
  - **Goal:** Get the bot ready for a live environment.
  - **Steps:**
    1.  Create a `requirements.txt` file (`pip freeze > requirements.txt`).
    2.  Write a startup script (e.g., a shell script) to activate the virtual environment and run the bot.
    3.  Ensure the bot token and any other sensitive information are handled exclusively through environment variables.

- **Chunk 5.2: Cloud Deployment**
  - **Goal:** Deploy the bot to a cloud server for 24/7 uptime.
  - **Steps:**
    1.  Choose a cloud provider (e.g., a small Linux VM on AWS, GCP, or DigitalOcean).
    2.  Set up the server environment: install Python, FFmpeg, and other system dependencies.
    3.  Clone the project repository to the server.
    4.  Set up the environment on the server (virtual environment, install requirements).
    5.  Set the `DISCORD_TOKEN` environment variable on the server.
    6.  Use a process manager like `systemd` or `supervisor` to run the bot as a service, ensuring it restarts automatically if it crashes.
    7.  Start the bot and monitor its logs to ensure it's running correctly.
