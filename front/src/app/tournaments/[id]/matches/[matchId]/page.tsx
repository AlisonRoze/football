import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Suspense } from "react";
import { CompletedTournament } from "@/components/completed-tournament";
import { getMatchProtocol, getTournament } from "@/lib/tournaments";

type Props = {
  params: Promise<{ id: string; matchId: string }>;
};

export function generateStaticParams() {
  const matches = getTournament("16-17")?.matches ?? [];
  return matches.map((match) => ({ id: "16-17", matchId: match.id }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { id, matchId } = await params;
  const protocol = getMatchProtocol(id, matchId);
  return { title: protocol ? `${protocol.match.homeTeam} — ${protocol.match.awayTeam}` : "Матч" };
}

export default function Page({ params }: Props) {
  return (
    <Suspense fallback={null}>
      <MatchContent params={params} />
    </Suspense>
  );
}

async function MatchContent({ params }: Props) {
  const { id, matchId } = await params;
  const protocol = getMatchProtocol(id, matchId);
  if (!protocol) notFound();
  return <CompletedTournament tournament={protocol.tournament} match={protocol.match} />;
}
