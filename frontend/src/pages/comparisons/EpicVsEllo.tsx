import ComparisonPage from "@/components/ComparisonPageTemplate";

// Competitor facts checked on 2026-12-17 against Epic's App Store listing,
// getepic.com/about and ello.com. Epic's listing shows many subscription
// prices with no labels for region or length, so this page doesn't quote an
// Epic price. Re-check all of it before editing.
const EpicVsElloComparison = () => {
  const product1 = {
    name: "Epic",
    tagline: "Digital library of kids' books, audiobooks and videos",
    pricing: {
      free: "Free in school, during the school day",
      paid: "Epic Family subscription",
      trial: "7-day free trial",
    },
    website: "https://www.getepic.com",
  };

  const product2 = {
    name: "Ello",
    tagline: "AI reading and math app that listens as kids read books",
    pricing: {
      free: "3 free activities a day",
      paid: "$19.99/mo or $199.99/yr for Ello Unlimited",
      trial: "Free daily activities, no card needed",
    },
    website: "https://www.ello.com",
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
      category: "What It Does",
      features: [
        {
          name: "Main job",
          product1: "A big library to read and listen to",
          product2: "Coaches your child through books",
          wordWiz: "Phonics practice with sound-by-sound feedback",
        },
        {
          name: "Listens as your child reads aloud",
          product1: "Not stated",
          product2: true,
          wordWiz: true,
        },
        {
          name: "Read-to-me books and audiobooks",
          product1: true,
          product2: "Not stated",
          wordWiz: false,
        },
        {
          name: "Size of library",
          product1: "40,000+ books, audiobooks and videos",
          product2: "Thousands of books",
          wordWiz: "No library. Sentences and stories are written for each child",
        },
        {
          name: "What the feedback points to",
          product1: "No reading feedback stated",
          product2: "Hints and help when your child gets stuck",
          wordWiz: "The exact sound inside each word",
        },
      ],
    },
    {
      category: "Price and Access",
      features: [
        {
          name: "Price at home",
          product1: "Paid Epic Family plan after a 7-day trial",
          product2: "3 free activities a day, or $19.99/mo",
          wordWiz: "Free",
        },
        {
          name: "Where it runs",
          product1: "Mobile app and web",
          product2: "iPhone, iPad and Android app",
          wordWiz: "Any web browser",
        },
        {
          name: "Offline reading",
          product1: true,
          product2: "Not stated",
          wordWiz: false,
        },
        {
          name: "Ages",
          product1: "12 and under",
          product2: "5 to 9",
          wordWiz: "5 to 8",
        },
      ],
    },
  ];

  const product1Details = {
    pros: [
      { text: "A huge library of 40,000+ books, audiobooks and videos" },
      { text: "Read-to-me books help kids who can't read independently yet" },
      { text: "Books can be downloaded to read offline" },
      { text: "Free for teachers and students during the school day" },
    ],
    cons: [
      { text: "Home use needs a paid Epic Family subscription after the trial" },
      { text: "It's a library, not a tutor. Its listing doesn't say it listens to your child read" },
    ],
    bestFor: [
      "Kids who already read and want lots of books",
      "Families who want audiobooks and read-to-me books",
      "Kids whose school already uses Epic",
    ],
    description:
      "Epic is a digital library for kids with more than 40,000 books, audiobooks and learning videos. Children can read on their own or have books read to them. It's free in schools during the school day, and families pay for Epic Family after a 7-day free trial.",
  };

  const product2Details = {
    pros: [
      { text: "Listens while your child reads books aloud and helps when they're stuck" },
      { text: "Covers reading and math in one app" },
      { text: "A free plan with 3 activities a day in the US, no credit card" },
      { text: "Parent reports, with up to 4 children on one account" },
    ],
    cons: [
      { text: "Unlimited lessons cost $19.99 a month or $199.99 a year" },
      { text: "On the free plan, the 3 daily activities are shared by the whole family" },
      { text: "Phone and tablet app only, with no Chromebook or laptop version listed" },
    ],
    bestFor: [
      "Kids ages 5 to 9 learning to read books on their own",
      "Families who want a coach, not just a library",
      "Kids who would also like math practice",
    ],
    description:
      "Ello is an app for ages 5 to 9 that listens while your child reads books aloud and gives hints when they get stuck. It covers math too. In the US you get 3 free activities a day, and Ello Unlimited costs $19.99 a month or $199.99 a year.",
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
      { text: "No books or audiobooks to browse" },
      { text: "Needs internet and a decent microphone. Cheap built-in mics make it less accurate" },
      { text: "English only, and built for ages 5 to 8" },
      { text: "Newer and smaller than Epic and Ello, and not formally studied yet" },
    ],
    bestFor: [
      "Kids ages 5 to 8 still learning to sound words out",
      "Children who keep missing the same sounds",
      "Families who want free phonics practice next to a book app",
    ],
    description:
      "Word Wiz AI is a free reading tutor that runs in the browser. Your child reads a sentence out loud, Word Wiz checks each sound in each word, and it shows which sound slipped. The next sentence is written to practice that sound.",
  };

  const verdict = {
    product1:
      "Choose Epic if your child already reads, or loves being read to, and you want as many books as possible. It's a library, so it won't coach your child through hard words.",
    product2:
      "Choose Ello if your child is learning to read books on their own and you want something that listens and helps along the way. The free plan is enough to try it.",
    wordWiz:
      "Choose Word Wiz AI if your child is still sounding words out and keeps getting stuck on the same sounds. It shows which sound went wrong and practices it next, for free.",
    overall:
      "Epic and Ello answer different questions. Epic gives your child lots to read, and Ello helps them read it. Word Wiz AI sits a step earlier: it works on the individual sounds that make decoding hard. A common setup is a library like Epic for reading for fun, plus a tool that listens. If cost matters, Word Wiz AI is the free one with no daily limit.",
  };

  const faqs = [
    {
      question: "What's the difference between Epic and Ello?",
      answer:
        "Epic is a digital library of more than 40,000 books, audiobooks and videos that kids read or listen to. Ello is a reading coach: it listens while your child reads a book aloud and helps when they get stuck. Epic's App Store listing doesn't say it listens to children read.",
    },
    {
      question: "Is Epic free?",
      answer:
        "Epic is free for teachers and students during the school day through Epic School. At home, families pay for Epic Family after a 7-day free trial. The price varies, so check the app for the current one.",
    },
    {
      question: "Is Ello free?",
      answer:
        "Partly. Ello's website says US families get 3 free reading and math activities a day, shared across the family, with no credit card. Ello Unlimited costs $19.99 a month or $199.99 a year.",
    },
    {
      question: "Can I use Word Wiz AI with Epic or Ello?",
      answer:
        "Yes. Word Wiz AI runs in a web browser and doesn't need anything else installed. Many families use it for a few minutes of phonics practice and keep a book app for longer reading.",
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
      metaTitle="Epic vs Ello vs Word Wiz AI: Which Reading App Fits Your Child?"
      metaDescription="Epic is a library of kids' books, Ello listens as kids read, and Word Wiz AI checks each sound for free. Compare what each does, price and ages."
      canonicalUrl="https://wordwizai.com/comparisons/epic-vs-ello-vs-word-wiz-ai"
      h1Title="Epic vs Ello vs Word Wiz AI: Which Reading App Fits Your Child?"
      introText="Epic, Ello and Word Wiz AI do different jobs. Epic is a digital library of more than 40,000 books, audiobooks and videos. Ello listens while your child reads books aloud and helps when they get stuck. Word Wiz AI is free and checks each sound in each word, then writes the next sentence around the sounds your child missed."
      verdict={verdict}
      faqs={faqs}
    />
  );
};

export default EpicVsElloComparison;
