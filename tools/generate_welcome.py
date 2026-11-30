"""Generate a spoken WELCOME audio file for the welcoming speaker advert.

    python tools/generate_welcome.py

Output: shop/static/shop/audio/welcome.mp3

VOICE NOTE: the requested voice is a *female voice from Uganda*. The TTS
engine (edge-tts / Microsoft neural voices) does NOT provide an `en-UG`
Ugandan voice (nor Luganda `lg-UG`). Available English regional FEMALE voices
include en-KE-AsiliaNeural (Kenya), en-TZ-ImaniNeural (Tanzania),
en-NG-EzinneNeural (Nigeria), en-ZA-LeahNeural (South Africa), en-GB/en-US.
We use **en-KE-AsiliaNeural** (East African female) as the closest available,
then you can REPLACE welcome.mp3 with a REAL Ugandan female recording keeping
the same filename. Requires internet once; needs `pip install edge-tts`.
"""

import asyncio
import os

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "shop", "static", "shop", "audio")
OUT = os.path.join(OUT_DIR, "welcome.mp3")

# Female East-African voice; swap for a real Ugandan female recording.
VOICE = os.environ.get("WELCOME_VOICE", "en-KE-AsiliaNeural")

TEXT = (
    "Welcome to Good Will Hardware! "
    "Quality hardware materials for you, live better, live longer. "
    "We are in Rwebikona, along Mbarara-Bushenyi Road, Mbarara City, Uganda. "
    "Call or WhatsApp us on zero seven six four one seven six six three two, "
    "or zero seven four three six four six zero five seven. "
    "Explore roofings, construction, plumbing, hand tools and safety tools. "
    "Thank you for choosing Good Will Hardware!"
)


async def main():
    import edge_tts
    os.makedirs(OUT_DIR, exist_ok=True)
    communicate = edge_tts.Communicate(TEXT, VOICE)
    await communicate.save(OUT)
    print("Wrote", OUT, "voice=", VOICE)


if __name__ == "__main__":
    asyncio.run(main())
