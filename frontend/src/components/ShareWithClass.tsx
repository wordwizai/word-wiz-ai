import { useState } from "react";
import { Link } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Check, Copy, Share2 } from "@/components/icons";
import type { PhonicsPattern } from "@/data/phonicsPatterns";
import { trackTryEvent } from "@/utils/analytics";

/**
 * Lets a teacher send one skill's /try page to a class, as a link or through
 * Google Classroom. The guest limits in backend/routers/guest.py are sized so
 * a class of 30 on one school network can use it at once.
 *
 * data-sitemap-ignore keeps this shared card out of the content hash in
 * scripts/prerender.mjs, so rewording it doesn't mark every page as updated.
 */
const ShareWithClass = ({ pattern }: { pattern: PhonicsPattern }) => {
  const [status, setStatus] = useState<"idle" | "copied" | "failed">("idle");
  const url = `https://wordwizai.com/try/${pattern.slug}`;
  // Google documents this address for sites that draw their own button:
  // https://developers.google.com/workspace/classroom/guides/sharebutton
  const classroomHref = `https://classroom.google.com/share?${new URLSearchParams({
    url,
    title: `Read out loud: ${pattern.displayName}`,
  })}`;

  const copy = async () => {
    trackTryEvent("try_share_click", pattern.slug, "practice_words_copy");
    try {
      await navigator.clipboard.writeText(url);
      setStatus("copied");
      setTimeout(() => setStatus("idle"), 2000);
    } catch {
      // Clipboard blocked: show the address so it can be copied by hand.
      setStatus("failed");
    }
  };

  return (
    <Card data-sitemap-ignore className="mb-8">
      <CardContent>
        <h2 className="mb-2 text-xl font-semibold">Share this with your class</h2>
        <p className="mb-4 text-muted-foreground">
          Each student opens the link and reads three sentences out loud. They
          don't need an account.
        </p>
        <div className="flex flex-col gap-3 sm:flex-row">
          <Button variant="outline" onClick={copy}>
            {status === "copied" ? <Check /> : <Copy />}
            <span aria-live="polite">
              {status === "copied" ? "Link copied" : "Copy link"}
            </span>
          </Button>
          <Button asChild variant="outline">
            <a
              href={classroomHref}
              target="_blank"
              rel="noopener noreferrer"
              onClick={() =>
                trackTryEvent("try_share_click", pattern.slug, "practice_words_classroom")
              }
            >
              <Share2 />
              Share to Google Classroom
            </a>
          </Button>
        </div>
        {status === "failed" && (
          <p role="status" className="mt-3 text-sm">
            Copy this link: <span className="select-all break-all font-medium">{url}</span>
          </p>
        )}
        <p className="mt-4 text-sm text-muted-foreground">
          Recordings go to our server and to Deepgram, a speech-to-text service.
          Word Wiz doesn't save them.{" "}
          <Link to="/privacy" className="text-primary underline underline-offset-4">
            Read the privacy policy
          </Link>
        </p>
      </CardContent>
    </Card>
  );
};

export default ShareWithClass;
