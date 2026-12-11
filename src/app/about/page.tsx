import type { Metadata } from "next";
import { PageTemplate } from "@/components/page-template";

export const metadata: Metadata = {
  title: "О проекте",
};

export default function AboutPage() {
  return (
    <PageTemplate
      title="О проекте"
      lead="Как устроен сайт и для кого собираются турниры."
    />
  );
}
