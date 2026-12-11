import type { Metadata } from "next";
import { IBM_Plex_Mono, Manrope, Source_Sans_3 } from "next/font/google";
import { SiteFooter } from "@/components/site-footer";
import { SiteHeader } from "@/components/site-header";
import "./globals.css";

const manrope = Manrope({
  variable: "--font-manrope",
  subsets: ["latin", "cyrillic"],
});

const plexMono = IBM_Plex_Mono({
  variable: "--font-plex-mono",
  subsets: ["latin", "cyrillic"],
  weight: "400",
});

const sourceSans = Source_Sans_3({
  variable: "--font-source-sans",
  subsets: ["latin", "cyrillic"],
  weight: ["400", "500", "600"],
});

export const metadata: Metadata = {
  title: {
    default: "Футбольные турниры",
    template: "%s · Футбольные турниры",
  },
  description: "Календарь, команды и новости любительских футбольных турниров.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
      <html lang="ru" className={`${manrope.variable} ${plexMono.variable} ${sourceSans.variable} h-full`}>
      <body className="flex min-h-full flex-col bg-paper font-sans text-ink antialiased">
        <div id="top" />
        <SiteHeader />
        {children}
        <SiteFooter />
      </body>
    </html>
  );
}
