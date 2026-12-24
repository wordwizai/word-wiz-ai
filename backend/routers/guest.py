"""Public "try it" analysis for visitors without an account.

A parent landing on a guide can have their child read a few practice
sentences out loud and get the same sound-level feedback signed-in users get,
before creating an account. Compared with /ai/analyze-audio this route:

- needs no login, and its only database write is one anonymous `users` row
  per browser (crud/guest_users.py) so try-mode visitors are counted,
- never stores the recording (cache_audio=False in preprocessing),
- skips the GPT next-sentence step (the page walks through fixed sentences),
- only scores sentences from the practice-word pages (data/phonics_patterns.json),
- is rate-limited per browser and per network, capped site-wide per hour, and
  runs a limited number of analyses at once so guests can't starve signed-in
  users.
"""

import asyncio
import json

from core.guest_limits import SlidingWindowLimiter, client_ip, normalize_sentence
from core.phonics_data import all_patterns
from crud.guest_users import parse_guest_id, record_guest_user
from database import get_db
from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile, status
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import StreamingResponse
from routers.handlers.audio_processing_handler import analyze_audio_guest_event_stream
from sqlalchemy.orm import Session

router = APIRouter()

# 16 kHz mono 16-bit WAV is 32 KB/s, so 20 s of audio (the guest duration cap)
# is about 640 KB. 1.5 MB leaves room for other encoders without letting
# anyone upload long recordings.
MAX_AUDIO_BYTES = 1_500_000

# Per browser: enough to read every sentence on a page a few times over. The
# browser picks its own id, so this keeps use fair but doesn't stop abuse.
PER_BROWSER_BURST = SlidingWindowLimiter(limit=15, window_seconds=10 * 60)
PER_BROWSER_DAILY = SlidingWindowLimiter(limit=60, window_seconds=24 * 60 * 60)
# Per network: a school often shares one IP, so this has to fit a class of 30
# reading three sentences each, with some retries. This is the real limit on
# one abuser. The daily number stays below SITE_HOURLY so that one network can
# never use up the whole site's hour.
PER_IP_BURST = SlidingWindowLimiter(limit=120, window_seconds=10 * 60)
PER_IP_DAILY = SlidingWindowLimiter(limit=300, window_seconds=24 * 60 * 60)
# Whole site: bounds the Deepgram/TTS bill if the limits above are dodged.
SITE_HOURLY = SlidingWindowLimiter(limit=400, window_seconds=60 * 60)

# The EC2 box has ~1.3 CPU for everything. Two guest analyses at a time keeps
# headroom for signed-in sessions; a guest waits up to QUEUE_WAIT_SECONDS for
# a slot before being told to try again.
GUEST_CONCURRENCY = 2
QUEUE_WAIT_SECONDS = 20
_guest_slots = asyncio.Semaphore(GUEST_CONCURRENCY)


def _load_allowed_sentences() -> set[str]:
    return {
        normalize_sentence(sentence)
        for pattern in all_patterns().values()
        for sentence in pattern["sentences"]
    }


ALLOWED_SENTENCES = _load_allowed_sentences()

_request_count = 0


def get_phoneme_assistant():
    """The one PhonemeAssistant the app already loaded.

    Imported lazily so this module (and its tests) don't load the ONNX model
    or need API keys at import time. Never construct a second one: memory is
    the binding limit on the server.
    """
    from routers.ai import phoneme_assistant

    return phoneme_assistant


async def _stream_with_slot(make_stream):
    """Run the analysis stream only while holding one of the guest slots.

    The slot is taken inside the generator, not before the response is
    returned. If the visitor disconnects before streaming starts, Starlette
    never runs the generator, so a slot taken up front would never be
    released and guest mode would stay "busy" until a restart.
    """
    try:
        await asyncio.wait_for(_guest_slots.acquire(), timeout=QUEUE_WAIT_SECONDS)
    except asyncio.TimeoutError:
        busy = {
            "type": "error",
            "data": {"message": "Try mode is very busy right now. Please try again in a moment."},
        }
        yield f"data: {json.dumps(busy)}\n\n"
        return
    try:
        async for chunk in make_stream():
            yield chunk
    finally:
        _guest_slots.release()


@router.post("/analyze-audio")
async def guest_analyze_audio(
    request: Request,
    attempted_sentence: str = Form(...),
    audio_file: UploadFile = File(...),
    guest_id: str | None = Form(None),
    phoneme_assistant=Depends(get_phoneme_assistant),
    db: Session = Depends(get_db),
):
    """Analyze one practice sentence for a visitor without an account (SSE)."""
    global _request_count

    if normalize_sentence(attempted_sentence) not in ALLOWED_SENTENCES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="That sentence isn't available in try mode.",
        )

    audio_bytes = await audio_file.read(MAX_AUDIO_BYTES + 1)
    if len(audio_bytes) > MAX_AUDIO_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="That recording was too long. Read just the one sentence and try again.",
        )

    ip = client_ip(request.client.host if request.client else None, request.headers)
    # Browser limits go first, so one browser that is over its own limit doesn't
    # use up its classmates' share of the network's.
    browser = parse_guest_id(guest_id)
    if (
        (browser and not (PER_BROWSER_BURST.hit(browser) and PER_BROWSER_DAILY.hit(browser)))
        or not PER_IP_BURST.hit(ip)
        or not PER_IP_DAILY.hit(ip)
    ):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="You've used up the free tries for now. Create a free account to keep practicing.",
        )
    if not SITE_HOURLY.hit("site"):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Try mode is very busy right now. Please try again in a little while.",
        )

    _request_count += 1
    if _request_count % 200 == 0:
        for limiter in (PER_BROWSER_BURST, PER_BROWSER_DAILY, PER_IP_BURST, PER_IP_DAILY):
            limiter.prune()

    # Only accepted readings count a visitor, so refused requests and crawlers
    # never add rows. Counting must never cost the visitor their feedback.
    counted = "no guest id sent (signed-in visitor or not the try page)"
    try:
        guest = await run_in_threadpool(record_guest_user, db, guest_id)
        if guest is not None:
            counted = f"guest user {guest.id}"
        elif guest_id:
            counted = "guest id was not a UUID"
    except Exception as e:
        counted = "guest user NOT recorded"
        print(f"Could not record guest user: {e!r}")

    print(f"Guest analysis accepted, {counted}")
    filename = audio_file.filename
    content_type = audio_file.content_type

    def make_stream():
        return analyze_audio_guest_event_stream(
            phoneme_assistant=phoneme_assistant,
            audio_bytes=audio_bytes,
            audio_filename=filename,
            audio_content_type=content_type,
            attempted_sentence=attempted_sentence,
        )

    return StreamingResponse(
        _stream_with_slot(make_stream),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "Connection": "keep-alive",
        },
    )
