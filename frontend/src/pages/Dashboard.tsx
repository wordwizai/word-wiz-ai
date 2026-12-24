import { useContext, useEffect, useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { ArrowRight, ChevronRight, Flame } from "@/components/icons";
import { AuthContext } from "@/contexts/AuthContext";
import { getSessions, getUserStatistics } from "@/api";
import { AppPage, PageHeader, SectionHeader } from "@/components/AppPage";
import ActivitiesList, {
  ActivitiesLoadError,
} from "@/components/ActivitiesList";
import DynamicIcon from "@/components/DynamicIcon";
import TeacherAssignments from "@/components/phonics/TeacherAssignments";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { getPatternBySlug, type PhonicsPattern } from "@/data/phonicsPatterns";
import { useActivities, useStartActivity } from "@/hooks/useActivities";
import { useMyAssignments, useStartPattern } from "@/hooks/usePhonics";
import {
  activityPastel,
  activityTypeLabel,
  friendlyDate,
  pickDailyActivities,
} from "@/lib/activities";
import { getTriedPattern } from "@/lib/triedPattern";

interface DashboardSession {
  id: number;
  created_at: string;
  is_completed: boolean;
  pattern_slug?: string | null;
  pattern_name?: string | null;
  activity: {
    id: number;
    title: string;
    activity_type: string;
    emoji_icon: string;
  };
}

const RECENT_LIMIT = 4;

// Where a new reader starts if they haven't read anything on /try: the same
// -at words /try opens with. The other picks can open on a sentence far too
// hard for a first try.
const FIRST_PATTERN_SLUG = "at-family";

// Phonics sessions all share one activity, so they're told apart by pattern.
const recentKey = (s: DashboardSession) =>
  s.pattern_slug ? `pattern:${s.pattern_slug}` : `activity:${s.activity.id}`;

const greeting = () => {
  const hour = new Date().getHours();
  if (hour < 12) return "Good morning";
  if (hour < 18) return "Good afternoon";
  return "Good evening";
};

const Dashboard = () => {
  const { user, token } = useContext(AuthContext);
  const navigate = useNavigate();
  const { activities, failed: activitiesFailed } = useActivities();
  const { start, startingId } = useStartActivity();
  const { start: startPattern, startingSlug } = useStartPattern();
  const { assignments } = useMyAssignments();

  const [sessions, setSessions] = useState<DashboardSession[] | null>(null);
  const [sessionsFailed, setSessionsFailed] = useState(false);
  const [streak, setStreak] = useState(0);
  const [triedPattern] = useState(() => getPatternBySlug(getTriedPattern() ?? ""));
  const firstPattern = triedPattern ?? getPatternBySlug(FIRST_PATTERN_SLUG);

  useEffect(() => {
    if (!token) return;
    getSessions(token)
      .then((data: DashboardSession[]) =>
        setSessions(
          [...data].sort(
            (a, b) =>
              new Date(b.created_at).getTime() -
                new Date(a.created_at).getTime() || b.id - a.id
          )
        )
      )
      .catch((error: unknown) => {
        console.error("Error fetching sessions:", error);
        setSessions([]);
        setSessionsFailed(true);
      });
    getUserStatistics(token)
      .then((stats) => setStreak(stats.current_streak))
      .catch((error: unknown) =>
        console.error("Error fetching statistics:", error)
      );
  }, [token]);

  const firstName = user?.full_name?.trim().split(/\s+/)[0];
  const dailyPicks = useMemo(
    () => (activities ? pickDailyActivities(activities) : null),
    [activities]
  );

  // The session to resume is the newest one that isn't finished. Finished
  // sessions can't be reopened (PracticeRouter bounces them), so in the
  // recent list they start a fresh session of the same activity instead.
  const resumable = sessions?.find((s) => !s.is_completed) ?? null;
  // One row per activity (per pattern for phonics). Every "Start" makes a new
  // session, so without this the list filled up with identical "Unlimited
  // Practice · Today" rows.
  const seen = new Set<string>(resumable ? [recentKey(resumable)] : []);
  const recent = (sessions ?? [])
    .filter((s) => {
      if (seen.has(recentKey(s))) return false;
      seen.add(recentKey(s));
      return true;
    })
    .slice(0, RECENT_LIMIT);

  const openSession = (session: DashboardSession) => {
    if (!session.is_completed) navigate(`/practice/${session.id}`);
    else if (session.pattern_slug) startPattern(session.pattern_slug);
    else start(session.activity.id);
  };

  return (
    <AppPage title="Dashboard">
      <PageHeader
        title={firstName ? `${greeting()}, ${firstName}` : "Welcome back"}
        actions={
          streak > 0 && (
            <p className="inline-flex items-center gap-2 rounded-full border bg-card px-4 py-2 text-sm font-medium text-foreground shadow-xs">
              <Flame className="size-4 text-pastel-coral-foreground" />
              {streak}-day streak
            </p>
          )
        }
      />

      {sessions === null ? (
        <Skeleton className="h-40 rounded-3xl" />
      ) : (
        resumable && (
          <ContinueCard
            session={resumable}
            onContinue={() => navigate(`/practice/${resumable.id}`)}
          />
        )
      )}

      {/* A failed fetch also leaves the list empty, and that reader may not
          be new. */}
      {sessions?.length === 0 && !sessionsFailed && firstPattern && (
        <StartHereCard
          pattern={firstPattern}
          tried={!!triedPattern}
          isStarting={startingSlug === firstPattern.slug}
          disabled={startingId !== null || startingSlug !== null}
          onStart={() => startPattern(firstPattern.slug)}
        />
      )}

      <TeacherAssignments assignments={assignments} onlyOpen limit={3} />

      <section aria-labelledby="picks-heading">
        <SectionHeader
          id="picks-heading"
          title="Today's picks"
          action={
            <Link
              to="/practice"
              className="inline-flex min-h-11 items-center gap-1 text-sm font-semibold text-primary hover:underline underline-offset-4"
            >
              All activities
              <ChevronRight className="size-4" />
            </Link>
          }
        />
        {activitiesFailed ? (
          <ActivitiesLoadError />
        ) : (
          <ActivitiesList activities={dailyPicks} />
        )}
      </section>

      {recent.length > 0 && (
        <section aria-labelledby="recent-heading">
          <SectionHeader id="recent-heading" title="Recent" />
          <ul className="divide-y overflow-hidden rounded-2xl border bg-card shadow-xs">
            {recent.map((session) => (
              <li key={session.id}>
                <RecentRow
                  session={session}
                  isStarting={
                    session.pattern_slug
                      ? startingSlug === session.pattern_slug
                      : startingId === session.activity.id
                  }
                  disabled={startingId !== null || startingSlug !== null}
                  onOpen={() => openSession(session)}
                />
              </li>
            ))}
          </ul>
        </section>
      )}
    </AppPage>
  );
};

const ContinueCard = ({
  session,
  onContinue,
}: {
  session: DashboardSession;
  onContinue: () => void;
}) => (
  <NextUpCard
    pastel={activityPastel(session.activity.id)}
    icon={session.activity.emoji_icon}
    eyebrow="Pick up where you left off"
    title={session.pattern_name ?? session.activity.title}
    detail={`${activityTypeLabel(session.activity.activity_type)} · ${friendlyDate(session.created_at)}`}
    buttonLabel="Keep reading"
    onClick={onContinue}
  />
);

const StartHereCard = ({
  pattern,
  tried,
  isStarting,
  disabled,
  onStart,
}: {
  pattern: PhonicsPattern;
  /** The child already read this pattern's first sentences on /try. */
  tried: boolean;
  isStarting: boolean;
  disabled: boolean;
  onStart: () => void;
}) => (
  <NextUpCard
    pastel={activityPastel(0)}
    icon="BookOpen"
    eyebrow={tried ? "Keep going from the try page" : "New here? Start with this one"}
    title={tried ? pattern.displayName : pattern.sampleSentences[0]}
    detail={`${tried ? "Words" : "A few easy words"} like ${pattern.words.slice(0, 3).join(", ")}, then short sentences. Or pick something else below.`}
    buttonLabel={isStarting ? "Starting…" : tried ? "Keep reading" : "Start reading"}
    disabled={disabled}
    onClick={onStart}
  />
);

// The one big card at the top of the dashboard: the next thing to read.
const NextUpCard = ({
  pastel,
  icon,
  eyebrow,
  title,
  detail,
  buttonLabel,
  disabled,
  onClick,
}: {
  pastel: ReturnType<typeof activityPastel>;
  icon: string;
  eyebrow: string;
  title: string;
  detail: string;
  buttonLabel: string;
  disabled?: boolean;
  onClick: () => void;
}) => (
  // Laid out by the card's own width, not the viewport's. On a tablet the
  // sidebar leaves ~450px, and a viewport breakpoint put the button on top
  // of the title.
  <section
    aria-labelledby="next-up-heading"
    className="@container rounded-3xl p-5 shadow-sm ring-1 ring-inset ring-black/5 sm:p-8 dark:shadow-black/50 dark:inset-shadow-2xs dark:inset-shadow-white/10"
    style={{ backgroundColor: pastel.background }}
  >
    <div className="flex flex-col gap-5 @xl:flex-row @xl:items-center @xl:gap-6">
    <div className="flex min-w-0 flex-1 items-center gap-4 sm:gap-6">
      <span
        className="flex size-14 shrink-0 items-center justify-center rounded-2xl bg-white/60 sm:size-20 dark:bg-white/10"
        style={{ color: pastel.foreground }}
      >
        <DynamicIcon
          name={icon}
          className="size-7 sm:size-10"
          fallback="BookOpen"
        />
      </span>

      <div className="min-w-0">
        <p className="text-sm font-medium text-foreground/70">{eyebrow}</p>
        <h2
          id="next-up-heading"
          className="mt-1 text-xl leading-tight font-bold tracking-tight sm:text-3xl"
          style={{ color: pastel.foreground }}
        >
          {title}
        </h2>
        <p className="mt-1 text-sm text-foreground/70">{detail}</p>
      </div>
    </div>

    <Button
      size="lg"
      onClick={onClick}
      disabled={disabled}
      className="h-14 w-full shrink-0 rounded-xl px-8 text-base font-semibold @xl:w-auto active:scale-[0.98]"
    >
      {buttonLabel}
      <ArrowRight className="size-5" />
    </Button>
    </div>
  </section>
);

const RecentRow = ({
  session,
  isStarting,
  disabled,
  onOpen,
}: {
  session: DashboardSession;
  isStarting: boolean;
  disabled: boolean;
  onOpen: () => void;
}) => {
  const pastel = activityPastel(session.activity.id);

  return (
    <button
      type="button"
      onClick={onOpen}
      disabled={disabled}
      className="flex min-h-16 w-full items-center gap-4 px-4 py-3 text-left transition-colors outline-none hover:bg-muted/60 focus-visible:bg-muted/60 disabled:cursor-default disabled:hover:bg-transparent sm:px-5"
    >
      <span
        className="flex size-10 shrink-0 items-center justify-center rounded-xl"
        style={{ backgroundColor: pastel.background, color: pastel.foreground }}
      >
        <DynamicIcon
          name={session.activity.emoji_icon}
          className="size-5"
          fallback="BookOpen"
        />
      </span>
      <span className="min-w-0 flex-1">
        <span className="block truncate font-medium text-foreground">
          {session.pattern_name ?? session.activity.title}
        </span>
        <span className="block text-sm text-muted-foreground">
          {activityTypeLabel(session.activity.activity_type)} ·{" "}
          {friendlyDate(session.created_at)}
        </span>
      </span>
      <span className="hidden text-sm font-medium text-muted-foreground sm:inline">
        {isStarting ? "Starting…" : session.is_completed ? "Read again" : "Resume"}
      </span>
      <ChevronRight className="size-4 shrink-0 text-muted-foreground" />
    </button>
  );
};

export default Dashboard;
