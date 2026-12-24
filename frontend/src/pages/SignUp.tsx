import { CreateAccountForm } from "@/components/create-account-form";
import { wordWizIcon } from "@/assets";
import { Link, Navigate, useSearchParams } from "react-router-dom";
import { Helmet } from "react-helmet-async";
import { useContext, useState } from "react";
import { AuthContext } from "@/contexts/AuthContext";
import { Info } from "@/components/icons";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";

// Set by the backend when it sends someone back without an account
// (routers/google_auth.py).
const GOOGLE_NOTICES: Record<string, string> = {
  cancelled: "Google sign-in was cancelled",
  failed: "Google sign-in didn't go through",
};

const SignUp = () => {
  const { token } = useContext(AuthContext);
  // Only bounce people who arrive already signed in. Checking the live
  // token would race the form's own redirect once sign-in succeeds.
  const [signedInOnArrival] = useState(() => !!token);
  const [searchParams] = useSearchParams();
  const googleNotice = GOOGLE_NOTICES[searchParams.get("google") ?? ""];
  if (signedInOnArrival) return <Navigate to="/dashboard" replace />;

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-background p-4">
      <Helmet>
        <title>Sign up | Word Wiz AI</title>
      </Helmet>

      {/* Brand header */}
      <Link to="/" className="flex items-center gap-3 mb-8">
        <div className="w-12 h-12 bg-primary/10 rounded-2xl flex items-center justify-center">
          <img src={wordWizIcon} alt="Word Wiz AI" className="w-9 h-9" />
        </div>
        <span className="text-xl font-bold text-foreground">
          Word Wiz <span className="text-primary">AI</span>
        </span>
      </Link>

      {googleNotice && (
        <Alert className="mb-4 max-w-md rounded-xl">
          <Info className="size-4" />
          <AlertTitle>{googleNotice}</AlertTitle>
          <AlertDescription>
            You can try Google again, or sign up with your email below.
          </AlertDescription>
        </Alert>
      )}

      <CreateAccountForm className="max-w-md w-full" />
    </div>
  );
};

export default SignUp;
