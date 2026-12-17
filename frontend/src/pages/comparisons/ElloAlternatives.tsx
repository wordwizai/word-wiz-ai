import ComparisonPage from "@/components/ComparisonPageTemplate";

// Competitor facts checked on 2026-12-17 against ello.com, readalong.google and
// Google's Read Along help page (support.google.com/readalong). Ello's own site
// is the source for its price; its App Store listing still shows older prices.
// Re-check both before editing this page.
const ElloAlternativesComparison = () => {
  const product1 = {
    name: "Ello",
    tagline: "AI reading and math app that listens as kids read books",
    pricing: {
      free: "3 free activities a day",
      paid: "$19.99/mo or $199.99/yr for Ello Unlimited",
      trial: "Free daily activities, no card needed",
    },
    website: "https://www.ello.com",
  };

  const product2 = {
    name: "Google Read Along",
    tagline: "Free reading buddy from Google",
    pricing: {
      free: "Free",
      trial: "Everything is free",
    },
    website: "https://readalong.google/",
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
          name: "What your child reads",
          product1: "A library of leveled books",
          product2: "Books, including decodable texts",
          wordWiz: "Short sentences and stories built around phonics patterns",
        },
        {
          name: "What the feedback points to",
          product1: "Hints and help when your child gets stuck",
          product2: "Help with words your child gets stuck on",
          wordWiz: "The exact sound inside each word",
        },
        {
          name: "Math practice",
          product1: true,
          product2: false,
          wordWiz: false,
        },
      ],
    },
    {
      category: "Price and Access",
      features: [
        {
          name: "Price",
          product1: "3 free activities a day, or $19.99/mo",
          product2: "Free",
          wordWiz: "Free",
        },
        {
          name: "Where it runs",
          product1: "iPhone, iPad and Android app",
          product2: "Android app, or web on any device",
          wordWiz: "Any web browser",
        },
        {
          name: "Works offline",
          product1: "Not stated",
          product2: "Android app only",
          wordWiz: false,
        },
        {
          name: "Ages",
          product1: "5 to 9",
          product2: "Not stated",
          wordWiz: "5 to 8",
        },
      ],
    },
  ];

  const product1Details = {
    pros: [
      { text: "Real books at your child's level, read aloud with a coach that listens" },
      { text: "Covers reading and math in one app" },
      { text: "A free plan with 3 activities a day in the US, no credit card" },
      { text: "Parent progress reports, with up to 4 children on one account" },
    ],
    cons: [
      { text: "Unlimited lessons cost $19.99 a month or $199.99 a year" },
      { text: "On the free plan, the 3 daily activities are shared by the whole family" },
      { text: "Phone and tablet app only, with no Chromebook or laptop version listed" },
    ],
    bestFor: [
      "Families who want a book-based reading coach",
      "Kids who would also like math practice",
      "Families who don't mind paying for unlimited use",
    ],
    description:
      "Ello is an app for ages 5 to 9 that listens while your child reads books aloud and gives hints when they get stuck. It now covers math too. In the US you get 3 free activities a day, and Ello Unlimited costs $19.99 a month or $199.99 a year.",
  };

  const product2Details = {
    pros: [
      { text: "Completely free" },
      { text: "Works on a phone, tablet or computer through the web" },
      { text: "The Android app keeps working offline once downloaded" },
      { text: "Stories in 11 languages" },
      { text: "Google says voice data is not stored after processing" },
    ],
    cons: [
      { text: "No iPhone or iPad app. Apple devices use the web version" },
      { text: "Help is given at the word level, not for the sounds inside a word" },
    ],
    bestFor: [
      "Families who want a free, book-based option",
      "Android households or practice without internet",
      "Kids reading in a language other than English",
    ],
    description:
      "Read Along is Google's free reading app. A reading buddy named Diya listens as your child reads books aloud and helps when they get stuck. It runs as an Android app or on the web, and the Android app works offline.",
  };

  const wordWizDetails = {
    pros: [
      { text: "Points to the exact sound your child missed, not just the word" },
      { text: "Writes the next sentence to practice that sound" },
      { text: "Free, with no ads, no subscription and no daily limit" },
      { text: "Runs in any browser, including school Chromebooks" },
      { text: "Recordings are scored and not saved" },
    ],
    cons: [
      { text: "Short sentences and stories, not a library of books" },
      { text: "Needs internet and a decent microphone. Cheap built-in mics make it less accurate" },
      { text: "English only, and built for ages 5 to 8" },
      { text: "Newer and smaller than Ello, and not formally studied yet" },
    ],
    bestFor: [
      "Kids ages 5 to 8 still learning to sound words out",
      "Children who keep missing the same sounds",
      "Families looking for a free alternative with no daily cap",
    ],
    description:
      "Word Wiz AI is a free reading tutor that runs in the browser. Your child reads a sentence out loud, Word Wiz checks each sound in each word, and it shows which sound slipped. The next sentence is written to practice that sound.",
  };

  const verdict = {
    product1:
      "Choose Ello if your child likes reading real books with a coach beside them, or you want reading and math in one app. The free plan is enough to try it, and the paid plan removes the daily limit.",
    product2:
      "Choose Read Along if you want a free, book-based app, use Android, need it to work offline, or want stories in a language other than English.",
    wordWiz:
      "Choose Word Wiz AI if your child is still learning to sound words out and keeps getting stuck on particular sounds. It shows which sound went wrong and practices it next, for free and with no daily cap.",
    overall:
      "If you're looking for an alternative to Ello because of the price or the daily limit, both Read Along and Word Wiz AI are free and both listen while your child reads. Read Along is closest to Ello's book-reading style. Word Wiz AI is different: it uses short practice sentences and looks at single sounds, which suits kids who are still decoding. Many families use a book app and a phonics tool side by side.",
  };

  const faqs = [
    {
      question: "Is there a free alternative to Ello?",
      answer:
        "Yes. Google Read Along and Word Wiz AI are both free and both listen as your child reads aloud. Ello itself has a free plan in the US with 3 reading and math activities a day, shared across the family. Unlimited use costs $19.99 a month or $199.99 a year, according to Ello's website.",
    },
    {
      question: "Does Ello work on a Chromebook or laptop?",
      answer:
        "Ello's website lists iPhone, iPad and Android phones and tablets. It doesn't list Chromebooks or laptops. Read Along has a web version for any device, and Word Wiz AI runs in any modern browser, including Chromebooks.",
    },
    {
      question: "How is Word Wiz AI different from Ello?",
      answer:
        "Ello has your child read books and helps when they get stuck. Word Wiz AI has your child read short sentences, checks each sound inside each word, and writes the next sentence around the sounds they missed. Ello also covers math. Word Wiz AI is free with no daily limit.",
    },
    {
      question: "Is there research behind these apps?",
      answer:
        "Ello publishes its own figures on its website. We haven't found independent studies of Read Along or Ello on their sites. Word Wiz AI hasn't been formally studied yet, so we don't make claims about how much it improves reading.",
    },
    {
      question: "What does my child need to use Word Wiz AI?",
      answer:
        "A browser, an internet connection and a microphone. A headset or a decent external mic works noticeably better than a cheap built-in laptop mic. You can try three sentences at wordwizai.com/try without an account.",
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
      metaTitle="Free Ello Alternatives: Ello vs Google Read Along vs Word Wiz AI"
      metaDescription="Looking for an app like Ello? Compare Ello with two free apps that also listen as kids read aloud: Google Read Along and Word Wiz AI."
      canonicalUrl="https://wordwizai.com/comparisons/ello-alternatives"
      h1Title="Free Ello Alternatives: Ello vs Google Read Along vs Word Wiz AI"
      introText="Ello listens while your child reads books aloud. It has 3 free activities a day in the US, and unlimited use costs $19.99 a month. If you want something free with no daily limit, Google Read Along and Word Wiz AI both listen as your child reads. Read Along is a free book app from Google. Word Wiz AI checks each sound in each word and writes the next sentence around the sounds your child missed."
      verdict={verdict}
      faqs={faqs}
    />
  );
};

export default ElloAlternativesComparison;
