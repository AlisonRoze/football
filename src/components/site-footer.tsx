export function SiteFooter() {
  return (
    <footer className="no-print relative h-[16.75rem] w-full overflow-hidden">
      <img
        src="/Union-4.svg"
        alt=""
        className="pointer-events-none absolute bottom-[-1.5rem] left-0 h-[18rem] w-auto -translate-x-[30%]"
      />
      <img
        src="/Union-4.svg"
        alt=""
        className="pointer-events-none absolute right-0 bottom-[-1.5rem] h-[18rem] w-auto translate-x-[30%]"
      />
      <div className="relative mx-auto flex w-[75rem] max-w-[calc(100%-2rem)] justify-end pt-20">
        <button
          type="button"
          className="flex w-[11.25rem] items-center justify-center gap-[0.625rem] rounded-[1.25rem] bg-[var(--Green,#00B956)] px-[2.5rem] py-[0.625rem] text-white"
        >
          Войти
        </button>
      </div>
    </footer>
  );
}
