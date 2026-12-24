import { useRef, useState, useEffect, useCallback } from "react";
import hark from "hark";
import { toast } from "sonner";
import { describeMicError, type MicPermission } from "@/lib/micHelp";
import { WarmMic } from "@/lib/warmMic";

// Stop on our own if the reader never pauses (or the room never goes quiet
// enough for hark to notice). Longer than any practice sentence takes.
const MAX_RECORDING_MS = 30_000;
// Anything shorter is an accidental double tap, not a reading attempt.
const MIN_RECORDING_SECONDS = 0.6;
// Peak sample level below which we treat the clip as silence (about -40 dBFS).
const SILENCE_PEAK = 0.01;
// How long the reader can be quiet before we stop for them. Beginning readers
// stop mid-sentence to sound out a word, and at 2 s the rest of the sentence
// was cut off and scored as missed.
const SILENCE_DELAY_MS = 4000;
// How much of that closing silence is sent. The rest is only waiting, and it
// would count toward the guest page's 20 s limit on recordings.
const KEPT_SILENCE_MS = 2000;
// A grown-up usually has to act on these, so give them time to read it.
const HELP_TOAST_MS = 10_000;
// One id, so a second failed tap updates the message instead of stacking it.
const MIC_HELP_ID = "mic-help";
// An open mic keeps the browser's recording indicator on, so let it go once
// nobody has tapped for a while. The next tap then opens it from cold.
const IDLE_RELEASE_MS = 2 * 60_000;

function encodeWAV(samples: Float32Array, sampleRate: number) {
  const buffer = new ArrayBuffer(44 + samples.length * 2);
  const view = new DataView(buffer);

  function writeString(view: DataView, offset: number, str: string) {
    for (let i = 0; i < str.length; i++) {
      view.setUint8(offset + i, str.charCodeAt(i));
    }
  }

  writeString(view, 0, "RIFF");
  view.setUint32(4, 36 + samples.length * 2, true);
  writeString(view, 8, "WAVE");
  writeString(view, 12, "fmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, 1, true);
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  writeString(view, 36, "data");
  view.setUint32(40, samples.length * 2, true);

  let offset = 44;
  for (let i = 0; i < samples.length; i++, offset += 2) {
    const s = Math.max(-1, Math.min(1, samples[i]));
    view.setInt16(offset, s < 0 ? s * 0x8000 : s * 0x7fff, true);
  }

  return new Blob([view], { type: "audio/wav" });
}

// One open microphone and the audio graph reading it, kept open between
// recordings (see WarmMic). `onChunk` is set only while a recording is
// collecting samples; the rest of the time they're dropped.
type Mic = {
  stream: MediaStream;
  audioContext: AudioContext;
  source: MediaStreamAudioSourceNode;
  processor: ScriptProcessorNode;
  onChunk: ((samples: Float32Array) => void) | null;
};

async function openMic(onLost: () => void): Promise<Mic> {
  const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  stream.getAudioTracks()[0]?.addEventListener("ended", onLost);
  const audioContext = new AudioContext();
  const source = audioContext.createMediaStreamSource(stream);
  const processor = audioContext.createScriptProcessor(4096, 1, 1);
  const mic: Mic = { stream, audioContext, source, processor, onChunk: null };
  processor.onaudioprocess = (event) =>
    mic.onChunk?.(event.inputBuffer.getChannelData(0));
  source.connect(processor);
  processor.connect(audioContext.destination);
  return mic;
}

function closeMic(mic: Mic) {
  mic.processor.disconnect();
  mic.source.disconnect();
  mic.stream.getTracks().forEach((track) => track.stop());
  mic.audioContext.close();
}

/** Null in older Safari and Firefox, which can't be asked. */
async function micPermissionStatus(): Promise<PermissionStatus | null> {
  try {
    return await navigator.permissions.query({ name: "microphone" });
  } catch {
    return null;
  }
}

/** Stays up until the mic works, the page is left, or it's closed. */
function showMicHelp(title: string, description: string) {
  toast.error(title, {
    id: MIC_HELP_ID,
    description,
    duration: Infinity,
    closeButton: true,
  });
}

export function useAudioRecorder(onFinish: (audioFile: File) => void) {
  const [isRecording, setIsRecording] = useState(false);
  const stopHandlerRef = useRef<(() => Promise<void>) | null>(null);
  // Ends the recording in progress (hark, timers, sample collection)
  // without sending anything. The mic itself stays open.
  const teardownRef = useRef<(() => void) | null>(null);
  // Guards the async gap in getUserMedia so a double tap can't start two
  // recordings.
  const busyRef = useRef(false);
  // Live input loudness (RMS, roughly 0-0.3 for speech). A ref rather than
  // state: it changes ~12 times a second and only the level meter reads it.
  const levelRef = useRef(0);
  const [mic] = useState(() => new WarmMic(openMic, closeMic, IDLE_RELEASE_MS));

  useEffect(() => {
    let active = true;
    // If the mic is already allowed, open it now so the first tap is
    // instant too.
    const warmIfAllowed = () =>
      micPermissionStatus().then((status) => {
        if (
          status?.state === "granted" &&
          active &&
          document.visibilityState === "visible"
        ) {
          void mic.warm();
        }
      });
    // Don't hold the mic for a background tab.
    const onVisibilityChange = () => {
      if (document.visibilityState === "hidden") mic.closeWhenIdle();
      else void warmIfAllowed();
    };
    // The open mic stays on the device it started with, so follow a
    // headset plugged in mid-practice.
    const onDeviceChange = () => {
      if (mic.current && !busyRef.current) {
        mic.close();
        void mic.warm();
      }
    };
    // Allowed from the browser's own settings: the help has done its job.
    let permission: PermissionStatus | null = null;
    const onPermissionChange = () => {
      if (permission?.state === "granted") toast.dismiss(MIC_HELP_ID);
    };
    void micPermissionStatus().then((status) => {
      if (!active) return;
      permission = status;
      permission?.addEventListener("change", onPermissionChange);
    });
    void warmIfAllowed();
    document.addEventListener("visibilitychange", onVisibilityChange);
    navigator.mediaDevices?.addEventListener("devicechange", onDeviceChange);
    return () => {
      active = false;
      document.removeEventListener("visibilitychange", onVisibilityChange);
      navigator.mediaDevices?.removeEventListener("devicechange", onDeviceChange);
      permission?.removeEventListener("change", onPermissionChange);
      toast.dismiss(MIC_HELP_ID);
      // Leaving the page mid-recording: release the mic, don't analyze.
      teardownRef.current?.();
      mic.close();
    };
  }, [mic]);

  const startRecording = useCallback(async () => {
    if (busyRef.current) return;
    busyRef.current = true;

    if (!navigator.mediaDevices?.getUserMedia) {
      // Old browser, or the page isn't served over https.
      showMicHelp(
        "Can't record here",
        "This browser can't record audio. Please try the latest Chrome, Edge, or Safari.",
      );
      busyRef.current = false;
      return;
    }

    // Resume while still inside the tap. A mic opened on page load, before
    // any tap, can have a suspended context, which delivers no samples.
    void mic.current?.audioContext.resume().catch(() => {});

    let opened: Mic | null;
    try {
      opened = await mic.startUsing();
    } catch (error) {
      console.error("Error starting audio recording:", error);
      // Usually a blocked or missing microphone. Without this the button
      // just did nothing, which a child can't diagnose.
      const permission: MicPermission =
        (await micPermissionStatus())?.state ?? "unknown";
      const { title, description } = describeMicError(
        error instanceof DOMException ? error : { name: "", message: "" },
        permission,
        navigator.userAgent,
      );
      showMicHelp(title, description);
      busyRef.current = false;
      return;
    }
    if (!opened) {
      // Closed while it was opening: the page was left or hidden.
      busyRef.current = false;
      return;
    }
    toast.dismiss(MIC_HELP_ID);
    const recordingMic = opened;
    const { stream, audioContext } = recordingMic;
    // A context first made by this tap was created after an await, so some
    // browsers (Safari especially) start it suspended; a suspended context
    // delivers no samples and the recording comes out empty.
    if (audioContext.state !== "running") {
      await audioContext.resume().catch(() => {});
    }

    const audioChunks: Float32Array[] = [];
    let sampleCount = 0;

    recordingMic.onChunk = (inputData) => {
      audioChunks.push(new Float32Array(inputData));
      sampleCount += inputData.length;
      let sum = 0;
      for (let i = 0; i < inputData.length; i++) sum += inputData[i] ** 2;
      levelRef.current = Math.sqrt(sum / inputData.length);
    };

    setIsRecording(true);

    let silenceTimer: ReturnType<typeof setTimeout> | null = null;
    let heardSpeech = false;
    // Where to end the clip when silence stopped it. Null when it was tapped.
    let endAtSample: number | null = null;
    const speechEvents = hark(stream, {
      threshold: -50,
      interval: 50,
      // Otherwise hark makes its own context, which nothing resumes in
      // Safari.
      audioContext,
    });
    speechEvents.on("speaking", () => {
      heardSpeech = true;
      if (silenceTimer) clearTimeout(silenceTimer);
    });
    speechEvents.on("stopped_speaking", () => {
      const quietFrom = sampleCount;
      silenceTimer = setTimeout(() => {
        endAtSample =
          quietFrom + Math.round((audioContext.sampleRate * KEPT_SILENCE_MS) / 1000);
        stopHandlerRef.current?.();
      }, SILENCE_DELAY_MS);
    });
    const maxTimer = setTimeout(() => stopHandlerRef.current?.(), MAX_RECORDING_MS);

    let isStopping = false;

    const teardown = () => {
      // hark polls on an interval until stopped; it used to keep running
      // after every recording. Stop it before clearing silenceTimer, because
      // stop() fires one last stopped_speaking, and the timer that sets
      // would otherwise end the next recording early.
      speechEvents.stop();
      if (silenceTimer) clearTimeout(silenceTimer);
      clearTimeout(maxTimer);
      levelRef.current = 0;
      recordingMic.onChunk = null;
      mic.stopUsing();
      stopHandlerRef.current = null;
      teardownRef.current = null;
      busyRef.current = false;
    };

    const stopHandler = async () => {
      if (isStopping) return;
      isStopping = true;
      const originalSampleRate = audioContext.sampleRate;
      teardown();
      setIsRecording(false);

      const length = Math.min(sampleCount, endAtSample ?? sampleCount);
      const mergedBuffer = new Float32Array(length);
      let offset = 0;
      let peak = 0;
      for (const recorded of audioChunks) {
        const chunk = recorded.subarray(0, length - offset);
        mergedBuffer.set(chunk, offset);
        offset += chunk.length;
        for (let i = 0; i < chunk.length; i++) {
          const v = Math.abs(chunk[i]);
          if (v > peak) peak = v;
        }
      }

      // Catch empty attempts here rather than spending a full (billed)
      // analysis on them and getting a confusing result back.
      if (length / originalSampleRate < MIN_RECORDING_SECONDS) {
        toast("That was too short", {
          description: "Tap the microphone, read the whole sentence out loud, then wait a moment.",
        });
        return;
      }
      if (!heardSpeech && peak < SILENCE_PEAK) {
        toast.error("We didn't hear anything", {
          description: "Check that the microphone is on and not muted, then tap it and read the sentence out loud.",
          duration: HELP_TOAST_MS,
        });
        return;
      }

      const offlineContext = new OfflineAudioContext(
        1,
        Math.floor((mergedBuffer.length * 16000) / originalSampleRate),
        16000,
      );

      const audioBuffer = offlineContext.createBuffer(
        1,
        mergedBuffer.length,
        originalSampleRate,
      );
      audioBuffer.getChannelData(0).set(mergedBuffer);

      const bufferSource = offlineContext.createBufferSource();
      bufferSource.buffer = audioBuffer;
      bufferSource.connect(offlineContext.destination);
      bufferSource.start(0);

      const renderedBuffer = await offlineContext.startRendering();

      const wavBlob = encodeWAV(renderedBuffer.getChannelData(0), 16000);
      const file = new File([wavBlob], "recording.wav", {
        type: "audio/wav",
      });
      onFinish(file);
    };

    stopHandlerRef.current = stopHandler;
    teardownRef.current = teardown;
  }, [onFinish, mic]);

  const stopRecording = useCallback(() => {
    stopHandlerRef.current?.();
  }, []);

  return { isRecording, startRecording, stopRecording, levelRef };
}
