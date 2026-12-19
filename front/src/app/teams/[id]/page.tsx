import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Suspense } from "react";
import { TeamPage } from "@/components/team-page";
import { getTeam, listTeamIds } from "@/lib/teams";

type Props = {
  params: Promise<{ id: string }>;
};

export function generateStaticParams() {
  return listTeamIds().map((id) => ({ id }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { id } = await params;
  const team = getTeam(id);
  return { title: team?.name ?? "Команда" };
}

export default function Page({ params }: Props) {
  return (
    <Suspense fallback={null}>
      <TeamContent params={params} />
    </Suspense>
  );
}

async function TeamContent({ params }: Props) {
  const { id } = await params;
  const team = getTeam(id);
  if (!team) notFound();
  return <TeamPage team={team} />;
}
