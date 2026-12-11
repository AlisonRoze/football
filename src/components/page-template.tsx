import type { ReactNode } from "react";

type PageTemplateProps = {
  title: string;
  lead: string;
  children?: ReactNode;
};

export function PageTemplate({ title, lead, children }: PageTemplateProps) {
  return (
    <main className="mx-auto w-full max-w-6xl px-5 py-12 sm:px-8 sm:py-16">
      <p className="text-xs font-semibold uppercase tracking-[0.18em] text-lawn">
        Раздел
      </p>
      <h1 className="mt-3 max-w-3xl text-4xl font-semibold tracking-tight text-pitch sm:text-5xl">
        {title}
      </h1>
      <p className="mt-4 max-w-2xl text-lg leading-8 text-muted">{lead}</p>
      <section className="mt-10 rounded-3xl border border-dashed border-line bg-white px-6 py-10 sm:px-10">
        {children ?? (
          <p className="max-w-xl text-base leading-7 text-muted">
            Шаблон страницы готов: шапка, навигация и подвал уже общие.
            Содержимое раздела можно добавить сюда.
          </p>
        )}
      </section>
    </main>
  );
}
