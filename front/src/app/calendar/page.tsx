import type { Metadata } from "next";
import { PageTemplate } from "@/components/page-template";

export const metadata: Metadata = {
  title: "Календарь",
};

export default function CalendarPage() {
  return (
    <PageTemplate
      title="Календарь"
      lead="Матчи по дням: соперники, поле и время начала."
    />
  );
}
