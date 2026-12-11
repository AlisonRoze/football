import type { Metadata } from "next";
import { PageTemplate } from "@/components/page-template";

export const metadata: Metadata = {
  title: "Контакты",
};

export default function ContactsPage() {
  return (
    <PageTemplate
      title="Контакты"
      lead="Сюда можно поставить форму заявки и способы связи с организаторами."
    />
  );
}
