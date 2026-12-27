// Small menu illustrations, kept inline so the first four requests need no artwork fetch.
const marks = {
  spicy: (
    <>
      <path
        fill="#ee6233"
        d="M30 11c5 2 4 8 0 13-6 7-16 10-26 8 8-3 13-8 16-16 2-5 6-7 10-5Z"
      />
      <path
        fill="#8da857"
        d="M20 15q1-7 9-6c0-3 3-5 6-6l1 3q-5 1-5 5 5 2 3 8-2-4-6-3l-2-3Z"
      />
      <path stroke="#fff0b7" d="M22 18q-1 4-5 7" />
    </>
  ),
  quick: (
    <>
      <path d="M19 4h7m-3 0v4m9 4 3-3m-2-2 4 4M3 16h7M1 21h7M4 26h6" />
      <circle cx="22" cy="22" r="13.5" fill="#ffd37e" />
      <circle cx="22" cy="22" r="10.5" fill="#fff8e9" stroke="none" />
      <path d="m22 15 0 7 5 3" />
      <path stroke="#b13614" d="M12 13q-4 4-4 9" />
    </>
  ),
  now: (
    <>
      <path d="M20 3v4M8 7l3 3m21-3-3 3M3 17l4 1m30-1-4 1" />
      <path fill="#ffb642" d="M10 23a10 10 0 0 1 20 0" />
      <path fill="#ef8051" d="M3 22h34q-2 9-13 11v2h-8v-2Q5 31 3 22Z" />
      <path d="M8 25q3 4 9 5" stroke="#ffe4ac" />
    </>
  ),
  usual: (
    <>
      <path fill="#ffd6c4" d="M7 12a15 15 0 1 1-1 14" />
      <path d="m6 6 1 7 7-1" />
      <path
        fill="#e85646"
        d="M21 28c-1-1-9-6-8-11 1-4 6-4 8 0 2-4 7-4 8 0 1 5-7 10-8 11Z"
      />
    </>
  ),
};
export function MenuMark({ name }: { name: keyof typeof marks }) {
  return (
    <svg
      width="36"
      height="36"
      viewBox="0 0 40 40"
      aria-hidden="true"
      stroke="#542e24"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
      fill="none"
    >
      {marks[name]}
    </svg>
  );
}
