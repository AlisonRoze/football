"use client";

import Image from "next/image";
import { useRef } from "react";

const matches = [
  { id: "18-1", date: "18 ОКТ 20:30 СР", place: "Краснофлотцев, 48", score: null },
  { id: "17-1", date: "17 ОКТ 20:30 СР", place: "Краснофлотцев, 48", score: null },
  { id: "14-1", date: "14 ОКТ 20:30 СР", place: "Краснофлотцев, 48", score: "4-3" },
  { id: "13-1", date: "13 ОКТ 20:30 СР", place: "Краснофлотцев, 48", score: "4-3" },
  { id: "13-2", date: "13 ОКТ 20:30 СР", place: "Краснофлотцев, 48", score: "4-3" },
  { id: "12-1", date: "12 ОКТ 18:00 СБ", place: "Краснофлотцев, 48", score: "2-1" },
  { id: "11-1", date: "11 ОКТ 20:30 ПТ", place: "Краснофлотцев, 48", score: "1-0" },
];

export function MatchesBlock() {
  const scroller = useRef<HTMLUListElement>(null);

  function scrollByCard(direction: -1 | 1) {
    const node = scroller.current;
    if (!node) return;
    const card = node.querySelector("li");
    const styles = getComputedStyle(node);
    const gap = Number.parseFloat(styles.columnGap || styles.gap) || 16;
    const width = card ? card.getBoundingClientRect().width + gap : 220;
    node.scrollLeft += direction * width;
  }

  return (
    <section
      aria-labelledby="matches-heading"
      className="relative mx-auto mt-8 w-[75rem] max-w-[calc(100%-2rem)] rounded-[2.5rem] bg-[#E6EEE4] px-6 py-8 sm:px-10 sm:py-9"
    >
      <h1 id="matches-heading" className="text-[1.75rem] font-semibold tracking-tight text-[#20251F]">
        Матчи
      </h1>

      <div className="relative mt-6">
        <button
          type="button"
          aria-label="Предыдущие матчи"
          onClick={() => scrollByCard(-1)}
          className="absolute top-1/2 left-0 z-10 -translate-x-1/2 -translate-y-1/2"
        >
          <Chevron direction="left" />
        </button>

        <ul
          ref={scroller}
          className="flex gap-4 overflow-x-auto scroll-smooth [scrollbar-width:none] [&::-webkit-scrollbar]:hidden"
        >
          {matches.map((match) => (
            <li
              key={match.id}
              className="flex w-[11.75rem] shrink-0 flex-col items-center rounded-[1.25rem] bg-white px-3 py-5 text-center sm:w-[calc((100%-4rem)/5)]"
            >
              <p className="text-[0.95rem] font-medium tracking-[0.01em] text-[#20251F]">
                {match.date}
              </p>
              <p className="mt-2 flex items-center justify-center gap-1 text-sm text-[#8A9188]">
                <PinIcon />
                {match.place}
              </p>
              <div className="mt-5 flex items-center justify-center gap-3">
                <Image
                  src="/cmd2.jpg"
                  alt="Эмблема первой команды"
                  width={48}
                  height={48}
                  className="h-12 w-12 object-contain"
                />
                <span className="min-w-10 text-xl font-semibold tracking-wide text-[#20251F]">
                  {match.score ?? "VS"}
                </span>
                <Image
                  src="/cmd1.jpg"
                  alt="Эмблема второй команды"
                  width={48}
                  height={48}
                  className="h-12 w-12 object-contain"
                />
              </div>
              <p className="mt-5 text-sm leading-5 text-[#8A9188]">Лига 1</p>
              <p className="text-sm leading-5 text-[#8A9188]">1 ТУР</p>
            </li>
          ))}
        </ul>

        <button
          type="button"
          aria-label="Следующие матчи"
          onClick={() => scrollByCard(1)}
          className="absolute top-1/2 right-0 z-10 translate-x-1/2 -translate-y-1/2"
        >
          <Chevron direction="right" />
        </button>
      </div>
    </section>
  );
}

function Chevron({ direction }: { direction: "left" | "right" }) {
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      width="40"
      height="40"
      viewBox="0 0 40 40"
      fill="none"
      aria-hidden="true"
      className={direction === "right" ? "-scale-x-100" : undefined}
    >
      <circle
        cx="20"
        cy="20"
        r="19.75"
        fill="#C7C7C7"
        fillOpacity="0.4"
        strokeWidth="0.5"
        stroke="#C6C6C6"
      />
      <path
        d="M23.72 27.7019C23.3466 28.0995 22.7411 28.0993 22.3675 27.7019L16.2801 21.2201C15.9066 20.8224 15.9066 20.1776 16.2801 19.7799L22.3675 13.2981C22.7411 12.9007 23.3466 12.9005 23.72 13.2981C24.0934 13.6957 24.0932 14.3406 23.72 14.7383L18.309 20.5L23.72 26.2617C24.0932 26.6594 24.0934 27.3043 23.72 27.7019Z"
        fill="black"
        fillOpacity="0.3"
      />
    </svg>
  );
}

function PinIcon() {
  return (
    <svg width="14" height="14" viewBox="0 0 14 14" fill="none" aria-hidden="true">
      <path
        d="M7 12.2S2.6 8.4 2.6 5.5a4.4 4.4 0 0 1 8.8 0c0 2.9-4.4 6.7-4.4 6.7Z"
        stroke="currentColor"
        strokeWidth="1.2"
      />
      <circle cx="7" cy="5.4" r="1.3" fill="currentColor" />
    </svg>
  );
}

