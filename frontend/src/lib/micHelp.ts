/** Explains a failed attempt to open the microphone in words a parent can act on. */
export interface MicHelp {
  title: string;
  description: string;
}

/** What the browser says about this site's microphone permission, if it can say. */
export type MicPermission = PermissionState | "unknown";

// Chrome, Firefox and Edge on an iPhone or iPad, where the microphone switch is
// in the Settings app rather than the browser.
const isOtherIosBrowser = (userAgent: string) =>
  /CriOS|FxiOS|EdgiOS/.test(userAgent);

const isSafari = (userAgent: string) =>
  /Version\/.*Safari\//.test(userAgent) && !/Android/.test(userAgent);

function describeBlockedMic(
  message: string,
  permission: MicPermission,
  userAgent: string,
): MicHelp {
  // Chrome's wording when macOS or Windows is what said no.
  if (/system/i.test(message)) {
    return {
      title: "Microphone is off for this browser",
      description:
        "Turn on microphone access for this browser in your device's privacy settings, then tap the microphone again.",
    };
  }
  // Safari asks once per page load, and it can report a blocked mic as "prompt"
  // (https://bugs.webkit.org/show_bug.cgi?id=257710), so cover both cases.
  if (isSafari(userAgent)) {
    return {
      title: "Microphone is off",
      description:
        "Refresh this page, tap the microphone and choose Allow. If it doesn't ask, allow the microphone for this site in Safari's website settings.",
    };
  }
  // The question was closed rather than answered, so the browser can ask again.
  if (permission === "prompt") {
    return {
      title: "The microphone needs a yes",
      description:
        "Tap the microphone again, then choose Allow when your browser asks.",
    };
  }
  if (isOtherIosBrowser(userAgent)) {
    return {
      title: "Microphone is off",
      description:
        "Open the Settings app, find this browser and turn on Microphone. Then come back and tap the microphone again.",
    };
  }
  return {
    title: "Microphone is off",
    description:
      "Open the icon beside the web address, allow the microphone for this site, then tap the microphone again.",
  };
}

export function describeMicError(
  error: { name: string; message: string },
  permission: MicPermission,
  userAgent: string,
): MicHelp {
  switch (error.name) {
    case "NotAllowedError":
    case "SecurityError":
      return describeBlockedMic(error.message, permission, userAgent);
    case "NotFoundError":
    case "OverconstrainedError":
      return {
        title: "No microphone found",
        description:
          "Plug in a microphone or check that it's turned on, then tap the microphone again.",
      };
    case "NotReadableError":
    case "AbortError":
      return {
        title: "Microphone is busy",
        description:
          "Another app (like a video call) is using the microphone. Close it, then tap the microphone again.",
      };
    default:
      return {
        title: "Microphone didn't start",
        description: "Please tap the microphone to try again.",
      };
  }
}
