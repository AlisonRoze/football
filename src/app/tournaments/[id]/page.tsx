import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Suspense } from "react";
import { TournamentDetail } from "@/components/tournament-detail";
import { getTournament } from "@/lib/tournaments";

type Props = {
  params: Promise<{ id: string }>;
};

export function generateStaticParams() {
  return [{ id: "16-17" }];
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { id } = await params;
  const tournament = getTournament(id);
  return { title: tournament?.name ?? "Турнир" };
}

export default function Page({ params }: Props) {
  return (
    <Suspense fallback={null}>
      <TournamentContent params={params} />
    </Suspense>
  );
}

async function TournamentContent({ params }: Props) {
  const { id } = await params;
  const tournament = getTournament(id);
  if (!tournament) notFound();
  return <TournamentDetail tournament={tournament} />;
}
