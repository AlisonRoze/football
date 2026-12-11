type SportFormatCardProps = {
  title: string;
  format: string;
};

export function SportFormatCard({ title, format }: SportFormatCardProps) {
  return (
    <div className="relative inline-flex min-h-[5.5rem] min-w-[16.5rem] flex-col items-center justify-center overflow-hidden rounded-[1.35rem] bg-[#E7F3E4] px-12 py-4 text-center text-[#20251F]">
      <img
        src="/Union-4.svg"
        alt=""
        className="pointer-events-none absolute -left-8 top-1/2 h-[7.5rem] w-auto -translate-y-1/2"
      />
      <img
        src="/Union-4.svg"
        alt=""
        className="pointer-events-none absolute -right-8 top-1/2 h-[7.5rem] w-auto -translate-y-1/2"
      />
      <p className="relative text-[1.05rem] font-semibold uppercase leading-tight tracking-[0.06em]">
        {title}
      </p>
      <p className="relative mt-1 text-[1.35rem] font-medium leading-tight tracking-[0.04em]">
        {format}
      </p>
    </div>
  );
}

