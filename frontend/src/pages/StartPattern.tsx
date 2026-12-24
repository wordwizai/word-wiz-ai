import { useContext, useEffect, useRef } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { startPatternSession } from "@/api";
import { AuthContext } from "@/contexts/AuthContext";
import { showErrorToast } from "@/utils/errorHandling";

// /practice/start/:slug opens a session for one phonics pattern and goes
// straight to it. Signing up from /try lands here, so the child carries on
// with the pattern they just read.
const StartPattern = () => {
  const { slug = "" } = useParams();
  const { token } = useContext(AuthContext);
  const navigate = useNavigate();
  // Strict Mode runs effects twice, which would start two sessions.
  const requested = useRef(false);

  useEffect(() => {
    if (requested.current) return;
    requested.current = true;
    startPatternSession(token ?? "", slug)
      // replace, so Back doesn't start the pattern again.
      .then((session) => navigate(`/practice/${session.id}`, { replace: true }))
      .catch((error: unknown) => {
        console.error("Failed to start pattern:", error);
        showErrorToast("Couldn't open that practice. You can start it from here.");
        navigate("/dashboard", { replace: true });
      });
  }, [slug, token, navigate]);

  return (
    <div className="flex min-h-dvh items-center justify-center" role="status">
      <p className="text-muted-foreground">Getting your words ready…</p>
    </div>
  );
};

export default StartPattern;
