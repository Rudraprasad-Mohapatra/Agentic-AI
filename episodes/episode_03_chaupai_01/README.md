# Episode 03: Chaupai 1 – Jai Hanuman Gyan Gun Sagar

### Workflow for Episode 03:
1. Write the narration script in `docs/voiceover_script.md`.
2. Generate audio with ElevenLabs into `audio/`.
3. Generate episode-specific B-roll clips into `raw_clips/`.
4. Edit `storyboard.json`.
5. Run `python scripts/assemble_episode.py episodes/episode_03_chaupai_01 --aspect both`.

Common hooks (Hanuman sanctum) and outros (Ghanta, Diyas, Saffron flag) are automatically resolved from `assets/common/clips/`!
