# Boson Higgs Audio TTS Reference

Use this reference when generating audition samples with Boson Higgs Audio TTS.

## Authentication

Read the API key from `BOSON_API_KEY`. Prefer a local `.env` file for development:

```bash
export BOSON_API_KEY="bai-..."
```

Never print, log, paste, or commit the key.

## Endpoint

Hosted API:

```text
POST https://api.boson.ai/v1/audio/speech
```

Core JSON fields:

- `model`: use `higgs-audio-v3-tts`.
- `input`: text to synthesize. It may contain inline control tags.
- `voice`: preset speaker name or custom voice ID. Use `default` when no approved voice is chosen.
- `response_format`: use `mp3` for audition files unless the user asks for another format.
- `ref_audio`: optional URL, data URI, base64, or local file converted by the helper script.
- `ref_text`: optional but recommended transcript of the reference audio.

## Inline Controls

Useful tag families:

- Emotion: `<|emotion:contentment|>`, `<|emotion:contemplation|>`, `<|emotion:amusement|>`, `<|emotion:sadness|>`, `<|emotion:anger|>`, `<|emotion:fear|>`, `<|emotion:surprise|>`.
- Style: `<|style:whispering|>`, `<|style:shouting|>`, `<|style:singing|>`.
- Prosody: `<|prosody:speed_slow|>`, `<|prosody:speed_fast|>`, `<|prosody:pitch_low|>`, `<|prosody:pitch_high|>`, `<|prosody:expressive_high|>`, `<|prosody:expressive_low|>`.
- Pauses: `<|prosody:pause|>`, `<|prosody:long_pause|>` inline where the break should occur.
- Sound effects: pair each tag with written sound, for example `<|sfx:laughter|>Hehe`.

Use at most 2-4 delivery tags per audition sample. Over-tagged prompts often sound less natural.

## Prompting For Auditions

Prefer:

```text
<|emotion:contemplation|><|prosody:expressive_high|>I know what you want me to say. But I need one more minute.
```

Avoid:

```text
Speak like a real person. Be ultra realistic. Sound exactly human and impossible to detect.
```

Naturalness usually comes from:

- Short spoken sentences.
- Clear emotional context.
- A few pauses where a person would think or react.
- One strong role direction rather than many conflicting traits.

## Reference Voices

Use reference voices only when the user confirms consent. A 5-30 second clean recording is usually enough. Convert unsupported audio formats to WAV or MP3 before sending. Provide a verbatim `ref_text` transcript when possible.

For reusable custom voices, use the Boson `/v1/voices` endpoint only when the user explicitly asks to create a reusable voice ID.

## Troubleshooting

- `401`: missing, malformed, revoked, or unauthorized API key.
- `400 input_too_long`: shorten the line or generate in chunks.
- Robotic delivery: simplify the line, reduce tags, add natural punctuation, or use an approved reference voice.
- Wrong character feel: update the voice direction and regenerate that role only.
