"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { navItems } from "@/lib/navigation";

const navLinkClass =
  "flex items-center justify-center gap-[0.625rem] px-[1.875rem] py-[0.9375rem] font-mono text-[1.25rem] leading-[130%] font-normal not-italic tracking-[0.025rem] uppercase";

function isActive(pathname: string, href: string) {
  if (href === "/") return pathname === "/";
  return pathname === href || pathname.startsWith(`${href}/`);
}

export function SiteHeader() {
  const pathname = usePathname();
  const [open, setOpen] = useState(false);

  useEffect(() => {
    setOpen(false);
  }, [pathname]);

  return (
    <header className="no-print sticky top-0 z-20 px-4 pt-6">
      <div className="mx-auto flex h-[7.5625rem] w-[75rem] max-w-full items-center justify-end gap-4 rounded-[3.75rem] bg-white px-8 text-[#20251F] shadow-[0_4px_10px_2px_rgba(118,123,116,0.20)] sm:px-10">
        <nav className="ml-auto hidden items-center lg:flex" aria-label="Основная">
          {navItems.map((item) => {
            const active = isActive(pathname, item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                aria-current={active ? "page" : undefined}
                className={`${navLinkClass} rounded-full transition-colors ${
                  active
                    ? "bg-[var(--Green,#00B956)] text-white"
                    : "text-[var(--Text-Black,#20251F)] hover:bg-[#20251F]/5"
                }`}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>

        <div className="flex items-center gap-2">
          
          <button
            type="button"
            className="inline-flex h-10 w-10 items-center justify-center rounded-full border border-[#20251F]/15 text-[#20251F] lg:hidden"
            aria-expanded={open}
            aria-controls="mobile-nav"
            onClick={() => setOpen((value) => !value)}
          >
            <span className="sr-only">
              {open ? "Закрыть меню" : "Открыть меню"}
            </span>
            <MenuIcon open={open} />
          </button>
        </div>
      </div>

      {open ? (
        <nav
          id="mobile-nav"
          className="border-t border-line bg-paper px-5 py-3 lg:hidden"
          aria-label="Основная"
        >
          <ul className="flex flex-col items-end gap-1">
            {navItems.map((item) => {
              const active = isActive(pathname, item.href);
              return (
                <li key={item.href}>
                  <Link
                    href={item.href}
                    aria-current={active ? "page" : undefined}
                    className={`${navLinkClass} rounded-2xl ${
                      active
                        ? "bg-[var(--Green,#00B956)] text-white"
                        : "text-[var(--Text-Black,#20251F)] hover:bg-[#20251F]/5"
                    }`}
                  >
                    {item.label}
                  </Link>
                </li>
              );
            })}
          </ul>
        </nav>
      ) : null}
    </header>
  );
}

function BallIcon() {
  return (
    <svg width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true">
      <circle cx="10" cy="10" r="8" stroke="currentColor" strokeWidth="1.6" />
      <path
        d="M10 4.2 12.2 7.4 15.6 8 13.4 10.7 14 14.2 10 12.6 6 14.2 6.6 10.7 4.4 8 7.8 7.4 10 4.2Z"
        stroke="currentColor"
        strokeWidth="1.2"
        strokeLinejoin="round"
      />
    </svg>
  );
}

function MenuIcon({ open }: { open: boolean }) {
  return (
    <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
      {open ? (
        <path
          d="M4 4.5 14 14.5M14 4.5 4 14.5"
          stroke="currentColor"
          strokeWidth="1.6"
          strokeLinecap="round"
        />
      ) : (
        <path
          d="M3 5h12M3 9h12M3 13h12"
          stroke="currentColor"
          strokeWidth="1.6"
          strokeLinecap="round"
        />
      )}
    </svg>
  );
}
