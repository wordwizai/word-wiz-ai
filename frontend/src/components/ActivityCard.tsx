import { ArrowRight, Loader2 } from "./icons";
import DynamicIcon from "./DynamicIcon";
import { activityTypeLabel, type Activity } from "@/lib/activities";
import { cn } from "@/lib/utils";

interface ActivityCardProps {
  activity: Activity;
  onStart: (activityId: number) => void;
  isStarting?: boolean;
  disabled?: boolean;
}

// The whole card is the button: one tap target, sized for small hands.
const ActivityCard = ({
  activity,
  onStart,
  isStarting = false,
  disabled = false,
}: ActivityCardProps) => {
  return (
    <button
      type="button"
      onClick={() => onStart(activity.id)}
      disabled={disabled}
      aria-busy={isStarting}
      aria-label={`Start ${activity.title}`}
      className={cn(
        "group flex h-full w-full flex-col rounded-2xl border border-border bg-card p-5 text-left",
        "transition-all duration-200 outline-none",
        "hover:border-primary/50 active:scale-[0.99]",
        "focus-visible:ring-[3px] focus-visible:ring-ring/60",
        "disabled:cursor-default disabled:hover:border-border",
        disabled && !isStarting && "opacity-60"
      )}
    >
      <span className="flex size-10 items-center justify-center rounded-xl bg-primary/10 text-primary">
        <DynamicIcon
          name={activity.emoji_icon}
          className="size-5"
          fallback="BookOpen"
        />
      </span>

      <span className="mt-4 text-xs font-medium text-muted-foreground">
        {activityTypeLabel(activity.activity_type)}
      </span>
      <span className="mt-0.5 text-lg font-semibold leading-snug text-foreground">
        {activity.title}
      </span>
      <span className="mt-2 line-clamp-2 text-sm leading-relaxed text-muted-foreground">
        {activity.description}
      </span>

      <span className="mt-auto inline-flex items-center gap-1.5 pt-5 text-sm font-semibold text-primary">
        {isStarting ? (
          <>
            <Loader2 className="size-4 animate-spin" />
            Starting…
          </>
        ) : (
          <>
            Start
            <ArrowRight className="size-4 transition-transform duration-200 group-hover:translate-x-0.5" />
          </>
        )}
      </span>
    </button>
  );
};

export default ActivityCard;
