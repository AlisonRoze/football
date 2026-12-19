import type { Metadata } from "next";
import { PageTemplate } from "@/components/page-template";

export const metadata: Metadata = {
  title: "Команды",
};

export default function TeamsPage() {
  return (
    <PageTemplate
      title="Команды"
      lead="Участники турниров, составы и страницы клубов."
    />
  );
}
