import type { Metadata } from "next";
import { TournamentsPage } from "@/components/tournaments-page";

export const metadata: Metadata = {
  title: "Все турниры",
};

export default function Page() {
  return <TournamentsPage />;
}
