import { test } from "node:test";
import assert from "node:assert/strict";
import { describeMicError } from "./micHelp.ts";

const CHROME =
  "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36";
const IPHONE_SAFARI =
  "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1";
const IPHONE_CHROME =
  "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/152.0.0.0 Mobile/15E148 Safari/604.1";

const blocked = (message = "Permission denied") => ({ name: "NotAllowedError", message });

test("a closed prompt says to tap again, not to dig through settings", () => {
  const help = describeMicError(blocked("Permission dismissed"), "prompt", CHROME);
  assert.match(help.description, /Tap the microphone again, then choose Allow/);
});

test("Safari gets the same steps whatever permission it reports", () => {
  for (const permission of ["prompt", "denied", "unknown"] as const) {
    const help = describeMicError(blocked(), permission, IPHONE_SAFARI);
    assert.match(help.description, /^Refresh this page.*Safari's website settings/);
  }
});

test("a blocked mic points at the setting for that browser", () => {
  const where = (ua: string) => describeMicError(blocked(), "denied", ua).description;
  assert.match(where(CHROME), /icon beside the web address/);
  assert.match(where(IPHONE_CHROME), /Settings app/);
});

test("a browser that can't report its permission gets the blocked steps", () => {
  assert.equal(
    describeMicError(blocked(), "unknown", CHROME).title,
    "Microphone is off",
  );
});

test("a block by the operating system points at the device, whatever the site setting", () => {
  const help = describeMicError(blocked("Permission denied by system"), "granted", CHROME);
  assert.match(help.description, /device's privacy settings/);
});

test("missing, busy and unknown failures keep their own advice", () => {
  const title = (name: string) =>
    describeMicError({ name, message: "" }, "granted", CHROME).title;
  assert.equal(title("NotFoundError"), "No microphone found");
  assert.equal(title("NotReadableError"), "Microphone is busy");
  assert.equal(title("TypeError"), "Microphone didn't start");
});
