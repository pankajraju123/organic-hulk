/** Decorative line-art sprigs for the hero frame (aria-hidden; uses currentColor). */
export function Botanical({ className = "" }: { className?: string }) {
  return (
    <svg aria-hidden viewBox="0 0 400 400" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" className={className}>
      <path d="M60 380C90 290 120 220 190 150" />
      <path d="M96 300c-30-6-52-26-60-56 30 4 52 22 60 56Z" />
      <path d="M118 252c4-32 22-56 52-66-2 32-20 56-52 66Z" />
      <path d="M132 220c-28-12-44-36-46-66 28 10 44 34 46 66Z" />
      <path d="M160 180c10-28 32-46 62-50-8 30-30 48-62 50Z" />
      <path d="M340 30c-40 70-60 140-60 240" />
      <path d="M300 120c26-14 54-14 78 0-26 14-52 14-78 0Z" />
      <path d="M292 170c-26-12-52-10-74 6 26 12 52 10 74-6Z" />
      <path d="M288 222c26-12 52-10 74 6-26 12-52 10-74-6Z" />
      <circle cx="232" cy="90" r="3" />
      <circle cx="248" cy="74" r="2" />
      <circle cx="70" cy="200" r="2.5" />
    </svg>
  );
}
