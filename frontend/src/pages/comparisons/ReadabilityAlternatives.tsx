import ComparisonPage from "@/components/ComparisonPageTemplate";

// Competitor facts checked on 2026-12-17 against readabilitytutor.com, the
// Readability App Store listing, and Microsoft's Reading Coach FAQ
// (support.microsoft.com). Readability's own pages disagree on the trial
// length (7 days in the text, 30 days in the banner and the App Store), so
// this page doesn't state one. Re-check all of it before editing.
const ReadabilityAlternativesComparison = () => {
  const product1 = {
    name: "Readability",
    tagline: "Paid AI reading tutor that listens to kids read books",
    pricing: {
      free: "Free trial",
      paid: "$19.99/mo, one price for up to 3 kids",
      trial: "Free trial",
    },
    website: "https://www.readabilitytutor.com",
  };

  const product2 = {
    name: "Microsoft Reading Coach",
    tagline: "Free reading fluency practice from Microsoft",
    pricing: {
      free: "Free",
      trial: "Free with a Microsoft account",
    },
    website: "https://coach.microsoft.com/",
  };

  const wordWiz = {
    name: "Word Wiz AI",
    tagline: "Free reading tutor that checks every sound",
    pricing: {
      free: "Free",
    },
    website: "https://wordwizai.com",
  };

  const comparisonFeatures = [
    {
      category: "Listening and Feedback",
      features: [
        {
          name: "Listens as your child reads aloud",
          product1: true,
          product2: true,
          wordWiz: true,
        },
        {
          name: "What the feedback points to",
          product1: "Problem words, plus comprehension questions",
          product2: "Words to practice, accuracy and reading speed",
          wordWiz: "The exact sound inside each word",
        },
        {
          name: "Comprehension questions",
          product1: true,
          product2: false,
          wordWiz: false,
        },
        {
          name: "What your child reads",
          product1: "A library of grade-level books",
          product2: "AI stories, leveled passages, or your own text",
          wordWiz: "Short sentences and stories built around phonics patterns",
        },
      ],
    },
    {
      category: "Price and Access",
      features: [
        {
          name: "Price",
          product1: "$19.99/mo after a free trial",
          product2: "Free",
          wordWiz: "Free",
        },
        {
          name: "Where it runs",
          product1: "iPhone, iPad, Android, Chromebook, Mac",
          product2: "Web browser or Windows app",
          wordWiz: "Any web browser",
        },
        {
          name: "Sign-in",
          product1: "Readability account",
          product2: "Microsoft account",
          wordWiz: "Free account (Google or email)",
        },
        {
          name: "Ages or grades",
          product1: "K to 6th grade",
          product2: "Most useful for 6 to 11",
          wordWiz: "5 to 8",
        },
      ],
    },
  ];

  const product1Details = {
    pros: [
      { text: "Listens as your child reads real books and helps with hard words" },
      { text: "Asks spoken comprehension questions about each story" },
      { text: "Parent dashboard with reading time, accuracy and speed" },
      { text: "Covers kindergarten through 6th grade" },
      { text: "One price covers up to three children" },
    ],
    cons: [
      { text: "$19.99 a month after the free trial" },
      { text: "Feedback is described in terms of words, not the sounds inside them" },
    ],
    bestFor: [
      "Kids who can read simple books and need fluency and comprehension",
      "Families with two or three readers to share one subscription",
      "Parents who want a book-based tutor and are fine paying for it",
    ],
    description:
      "Readability is a paid AI reading tutor. Your child reads books aloud, the tutor listens and helps with problem words, and then it asks questions about the story. Its website lists $19.99 a month, the same price for one child as for three.",
  };

  const product2Details = {
    pros: [
      { text: "Free for any family with a personal Microsoft account" },
      { text: "Kids can make their own AI stories by picking a character and setting" },
      { text: "Collects missed words into a practice list" },
      { text: "Microsoft says voice data is processed on the device and not stored" },
    ],
    cons: [
      { text: "Needs a Microsoft account" },
      { text: "Focused on fluency, so it fits kids who can already read simple text" },
      { text: "US English only" },
    ],
    bestFor: [
      "Kids ages 6 to 11 building reading fluency",
      "Families who want a free option close to what Readability does",
      "Readers who would enjoy making their own stories",
    ],
    description:
      "Reading Coach is Microsoft's free fluency tool. Children read AI-written stories, leveled passages or text a parent adds, and it tracks accuracy and collects words to practice. Microsoft says it is most useful for ages 6 to 11.",
  };

  const wordWizDetails = {
    pros: [
      { text: "Points to the exact sound your child missed, not just the word" },
      { text: "Writes the next sentence to practice that sound" },
      { text: "Free, with no ads and no subscription" },
      { text: "Runs in any browser, including school Chromebooks" },
      { text: "Recordings are scored and not saved" },
    ],
    cons: [
      { text: "Built for younger readers (5 to 8), not upper elementary" },
      { text: "No comprehension questions and no library of books" },
      { text: "Needs internet and a decent microphone. Cheap built-in mics make it less accurate" },
      { text: "Newer and smaller than Readability, and not formally studied yet" },
    ],
    bestFor: [
      "Kids ages 5 to 8 still learning to sound words out",
      "Children who keep mixing up the same sounds",
      "Families who want a free tool for the decoding stage",
    ],
    description:
      "Word Wiz AI is a free reading tutor for ages 5 to 8. Your child reads a sentence out loud, Word Wiz checks each sound in each word, and it shows which sound slipped. The next sentence is written to practice that sound.",
  };

  const verdict = {
    product1:
      "Choose Readability if your child can already read simple books and you want a tutor that also checks comprehension, and the monthly price works for you. It covers a wider age range than the other two.",
    product2:
      "Choose Reading Coach if you want a free tool that does something close to Readability's fluency practice. It fits kids from about 6 to 11 who can already read simple text.",
    wordWiz:
      "Choose Word Wiz AI if your child is younger or still sounding words out, and the trouble is specific sounds rather than speed or understanding. It shows which sound went wrong and practices it next.",
    overall:
      "Readability and Reading Coach are mostly about fluency: reading whole passages more smoothly and accurately. Readability adds comprehension questions and charges for it, while Reading Coach is free. Word Wiz AI is for an earlier stage, when a child is still learning which letters make which sounds. If your child is past that stage, Reading Coach is the closest free alternative to Readability. If they aren't, start with Word Wiz AI.",
  };

  const faqs = [
    {
      question: "How much does Readability cost?",
      answer:
        "Readability's website lists $19.99 a month, the same price for one child as for three, after a free trial. Its App Store listing also shows a $139.99 annual plan. Check the app for the current price in your country.",
    },
    {
      question: "Is there a free alternative to Readability?",
      answer:
        "Yes. Microsoft Reading Coach is free with a personal Microsoft account and also listens as your child reads. Word Wiz AI is free too, but it is built for younger readers who are still learning to sound words out.",
    },
    {
      question: "Which app is best for a kindergartener?",
      answer:
        "Microsoft says Reading Coach is most useful from age 6, and Readability is built around reading whole books. For a child in kindergarten or 1st grade who is still learning letter sounds and blending, Word Wiz AI's short sentences and sound-level feedback are a better fit.",
    },
    {
      question: "Do these apps keep my child's voice recordings?",
      answer:
        "Microsoft says Reading Coach processes voice data on the device and doesn't store it. Word Wiz AI sends the recording to its server to score each sound, and to Deepgram for speech-to-text, and doesn't save it. Readability's App Store and website pages we checked don't explain how recordings are handled, so check its privacy policy.",
    },
    {
      question: "Has Word Wiz AI been tested in a study?",
      answer:
        "Not yet. Word Wiz AI hasn't been formally studied, so we don't claim a specific improvement in reading. You can try three sentences at wordwizai.com/try without an account and judge for yourself.",
    },
  ];

  return (
    <ComparisonPage
      product1={product1}
      product2={product2}
      wordWiz={wordWiz}
      comparisonFeatures={comparisonFeatures}
      product1Details={product1Details}
      product2Details={product2Details}
      wordWizDetails={wordWizDetails}
      metaTitle="Readability Alternatives: Readability vs Microsoft Reading Coach vs Word Wiz AI"
      metaDescription="Readability costs $19.99 a month. Compare it with two free apps that also listen as kids read aloud: Microsoft Reading Coach and Word Wiz AI."
      canonicalUrl="https://wordwizai.com/comparisons/readability-alternatives"
      h1Title="Readability Alternatives: Readability vs Microsoft Reading Coach vs Word Wiz AI"
      introText="Readability is an AI reading tutor that listens while your child reads books aloud and then asks questions about the story. It costs $19.99 a month after a free trial. Microsoft Reading Coach is a free fluency tool that also listens. Word Wiz AI is free too, and it's built for an earlier stage: it checks each sound in each word for kids who are still learning to sound words out."
      verdict={verdict}
      faqs={faqs}
    />
  );
};

export default ReadabilityAlternativesComparison;
