// The phonics pattern this visitor last read on /try, so a new account carries
// on with it. sessionStorage survives the Google sign-in round trip and is
// gone when the tab closes. Nothing is sent to the server.
const KEY = "wordwiz.triedPattern";

export function rememberTriedPattern(slug: string) {
  try {
    sessionStorage.setItem(KEY, slug);
  } catch {
    // Storage blocked; the dashboard suggests its default pattern instead.
  }
}

export function getTriedPattern(): string | null {
  try {
    return sessionStorage.getItem(KEY);
  } catch {
    return null;
  }
}

/** Opens a practice session for the pattern (pages/StartPattern.tsx). */
export const startPatternPath = (slug: string) => `/practice/start/${slug}`;
