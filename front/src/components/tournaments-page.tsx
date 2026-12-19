import Link from "next/link";
import { tournamentCards } from "@/lib/tournaments";

export function TournamentsPage() {
  return (
    <main className="mx-auto w-[75rem] max-w-[calc(100%-2rem)] pt-10">
      <h1 className="text-xl font-semibold uppercase tracking-[0.04em] text-[#20251F]">
        Все турниры
      </h1>
      <ul className="mt-8 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {tournamentCards.map((item) => (
          <li key={item.id}>
            <Link href={`/tournaments/${item.tournamentId}`} className="block rounded-[1.35rem] border border-[#D7E6D4] bg-[#E7F0E4] p-3">
              <div className="flex min-h-[13.5rem] flex-col items-center justify-center rounded-[1.1rem] bg-white px-4 text-center text-[#20251F]">
                <p className="text-lg font-semibold uppercase tracking-[0.04em]">{item.sport}</p>
                <p className="mt-2 text-2xl font-medium tracking-[0.02em]">{item.format}</p>
              </div>
              <div className="px-2 pt-3 pb-2">
                <p className="text-sm font-medium text-[#20251F]">{item.name}</p>
                <p className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-xs text-[#7C877E]">
                  <span>{item.dates}</span>
                  <span>{item.teams}</span>
                  <span>{item.status}</span>
                </p>
              </div>
            </Link>
          </li>
        ))}
      </ul>
    </main>
  );
}
