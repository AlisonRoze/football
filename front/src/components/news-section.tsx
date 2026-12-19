import Image from "next/image";

const playersPhoto = "/2150405441%201.png";
const stadiumPhoto = "/image%203.png";

const stories = [
  { title: "Награждение Лига 1", date: "14.01.25" },
  { title: "Награждение Лига 1", date: "14.01.25" },
  { title: "Награждение Лига 1", date: "14.01.25" },
  { title: "Награждение Лига 1", date: "14.01.25" },
];

export function NewsSection() {
  return (
    <section className="mx-auto mt-8 w-[75rem] max-w-[calc(100%-2rem)]" aria-label="Новости">
      <div className="grid gap-4 lg:grid-cols-[minmax(0,1.65fr)_minmax(0,1fr)] lg:grid-rows-2">
        <article className="relative min-h-[20rem] overflow-hidden rounded-[1.6rem] lg:row-span-2 lg:min-h-[26rem]">
          <Image
            src={playersPhoto}
            alt=""
            fill
            priority
            sizes="(min-width: 1024px) 740px, 100vw"
            className="object-cover"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-black/75 via-black/15 to-transparent" />
          <div className="absolute inset-x-0 bottom-0 p-5 text-white sm:p-6">
            <p className="text-sm text-white/90">30.09.2026</p>
            <h2 className="mt-2 text-2xl font-semibold tracking-tight sm:text-[1.75rem]">
              Сезон 2026/2027 стартовал
            </h2>
          </div>
        </article>

        <StadiumCard />
        <StadiumCard />
      </div>

      <ul className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {stories.map((story, index) => (
          <li key={index}>
            <article>
              <div className="relative aspect-[16/10] overflow-hidden rounded-[1.25rem]">
                <Image
                  src={playersPhoto}
                  alt=""
                  fill
                  sizes="(min-width: 1024px) 280px, 50vw"
                  className="object-cover"
                />
              </div>
              <h3 className="mt-3 text-base font-medium text-[#20251F]">{story.title}</h3>
              <p className="mt-2 text-sm text-[#20251F]">{story.date}</p>
            </article>
          </li>
        ))}
      </ul>
    </section>
  );
}

function StadiumCard() {
  return (
    <article className="relative min-h-[9.5rem] overflow-hidden rounded-[1.4rem]">
      <Image
        src={stadiumPhoto}
        alt=""
        fill
        sizes="(min-width: 1024px) 420px, 100vw"
        className="object-cover"
      />
      <div className="absolute inset-0 bg-gradient-to-t from-black/75 via-black/20 to-black/10" />
      <div className="absolute inset-x-0 bottom-0 p-4 text-white sm:p-5">
        <p className="text-sm text-white/90">30.09.2026</p>
        <h2 className="mt-2 text-lg font-semibold leading-snug">Правила прохождения на стадион</h2>
      </div>
    </article>
  );
}
