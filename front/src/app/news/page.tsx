import type { Metadata } from "next";
import { PageTemplate } from "@/components/page-template";

export const metadata: Metadata = {
  title: "Новости",
};

export default function NewsPage() {
  return (
    <PageTemplate
      title="Новости"
      lead="Итоги туров, объявления организаторов и изменения в расписании."
    />
  );
}
