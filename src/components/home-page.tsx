import Link from "next/link";
import { MatchesBlock } from "@/components/matches-block";
import { NewsSection } from "@/components/news-section";
import { SportFormatCard } from "@/components/sport-format-card";



export function HomePage() {
  return (
    <main>
      <MatchesBlock />

      <div className="mx-auto mt-15 flex w-[75rem] max-w-[calc(100%-1rem)] flex-wrap items-center justify-between gap-4">
        <SportFormatCard title="мини - футбол" format="7x7" />
        <SportFormatCard title="мини - футбол" format="6x6" />
        <SportFormatCard title="мини - футбол" format="11x11" />
        <SportFormatCard title="футбол" format="5x5" />
      </div>

      <NewsSection />

    
    </main>
  );
}
