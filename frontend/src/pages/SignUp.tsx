import { CreateAccountForm } from "@/components/create-account-form";
import { wordWizIcon } from "@/assets";
import { Link, Navigate } from "react-router-dom";
import { Helmet } from "react-helmet-async";
import { useContext, useState } from "react";
import { AuthContext } from "@/contexts/AuthContext";

const SignUp = () => {
  const { token } = useContext(AuthContext);
  // Only bounce people who arrive already signed in. Checking the live
  // token would race the form's own redirect once sign-in succeeds.
  const [signedInOnArrival] = useState(() => !!token);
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

      <CreateAccountForm className="max-w-md w-full" />
    </div>
  );
};

export default SignUp;
